#!/usr/bin/env python3
"""Everything the loop needs from the owner, asked once in the owner's own Terminal: ./start_autopilot.sh --setup
The mail password is typed hidden, tried at Google first, and kept only in .env on this Mac."""
import getpass
import imaplib
import os
import re
import subprocess
import sys
from pathlib import Path

import dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core import mailer  # noqa: E402


def refused() -> str:
    """'' = reels can be mailed and the answers can be read"""
    if said := mailer.trouble():
        return "Google refused it." if "refused" in said else said
    try:
        with imaplib.IMAP4_SSL(os.environ.get("IMAP_HOST") or "imap.gmail.com", timeout=60) as m:
            m.login(os.environ["SMTP_USER"], mailer.password())
    except imaplib.IMAP4.error as e:
        return f"Sending works, but Gmail does not let the loop read your answers ({e})."
    return ""


def mail() -> None:
    print("1. MAIL. Reels come to your Gmail and you answer there with yes or no. For that the loop needs an app password:\n"
          "   16 letters that work only for mail. Never type your normal Google password here, it does not work.\n"
          "   The page opens now. Type a name, for example clipping, press Create, copy the 16 letters.\n"
          "   Page says it is not available? Turn on 2-Step Verification first (myaccount.google.com, Security), then run this again.\n")
    subprocess.run(["open", "https://myaccount.google.com/apppasswords"])
    while True:
        user = input("   Your Gmail address: ").strip()
        word = "".join(getpass.getpass("   Paste the 16 letters (you will not see them), then Enter: ").split())
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.\w+", user) or not re.fullmatch(r"[A-Za-z0-9]{16}", word):
            print("   That is not a mail address and 16 letters. Once more.\n"); continue
        os.environ |= {"OWNER_EMAIL": user, "SMTP_USER": user, "SMTP_PASS": word}
        if not (said := refused()):
            break
        print(f"   {said} Once more.\n")
    for k in ("OWNER_EMAIL", "SMTP_USER", "SMTP_PASS"):
        dotenv.set_key(ROOT / ".env", k, os.environ[k])
    print("   Mail works.\n")


def switch(name: str, question: str) -> None:
    while (a := input(f"{question} [y/n] ").strip().lower()[:1]) not in ("y", "n"):
        pass
    f = ROOT / "config" / "autopilot.yaml"
    new, n = re.subn(rf"(?m)^{name}: *(true|false)\b", f"{name}: {'true' if a == 'y' else 'false'}", f.read_text())
    if n != 1:
        sys.exit(f"{name} is not in {f}")
    f.write_text(new)


def main() -> int:
    try:
        if mailer.trouble():
            mail()
        else:
            print("1. MAIL works already.\n")
        switch("posting", "2. POSTING. A reel you said yes to: may it go public by itself, and its draft and link to the campaign site?")
        switch("youtube_studio_upload", "3. YOUTUBE. Also upload it to your channel @scalemindsetdaily? YouTube brought 69 % of your views.")
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Run the same command again any time."); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
