#!/usr/bin/env python3
"""The setup command asks the owner for everything once. Stand-ins for keyboard, browser and Google: nothing real is read, stored or sent.
Run: .venv/bin/python tests/test_setup.py"""
import builtins
import contextlib
import imaplib
import io
import os
import smtplib
import sys
import tempfile
import types
from pathlib import Path

import dotenv

for k in ("OWNER_EMAIL", "SMTP_USER", "SMTP_PASS", "SMTP_HOST", "IMAP_HOST", "RESEND_API_KEY"):
    os.environ.pop(k, None)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import setup_owner as S  # noqa: E402

S.ROOT = T = Path(tempfile.mkdtemp())
(T / "config").mkdir()
(T / "config" / "autopilot.yaml").write_text("production: false   # one\nposting: false      # two\nyoutube_studio_upload: false  # three\n")
(T / ".env").write_text("# keys\nKEEP='a b'\nSMTP_PASS=\n"); (T / ".env").chmod(0o600)
RIGHT, tried, opened = "abcdefghijklmnop", [], []


class Google:
    def __init__(self, *_a, **_k): pass
    def __enter__(self): return self
    def __exit__(self, *_a): pass
    def login(self, _user, password):
        tried.append(password)
        if password != RIGHT:
            raise smtplib.SMTPAuthenticationError(535, b"no")


smtplib.SMTP_SSL = imaplib.IMAP4_SSL = Google
S.subprocess = types.SimpleNamespace(run=lambda a, **_k: opened.append(a[-1]))


def run(typed, hidden=()):
    typed, hidden, out = iter(typed), iter(hidden), io.StringIO()
    builtins.input = lambda q="": print(q) or next(typed)
    S.getpass = types.SimpleNamespace(getpass=lambda q="": print(q) or next(hidden))
    with contextlib.redirect_stdout(out):
        code = S.main()
    assert next(typed, None) is None and next(hidden, None) is None, "asked less than expected"
    return code, out.getvalue()


code, said = run(["me", "me@example.com", "me@example.com", " me@example.com ", "maybe", "y", "n"], ["x", "my normal password!", "aaaa bbbb cccc dddd", "abcd\u00a0efgh ijkl mnop"])
keys, conf = dotenv.dotenv_values(T / ".env"), (T / "config" / "autopilot.yaml").read_text()
assert code == 0 and opened == ["https://myaccount.google.com/apppasswords"]
assert tried == ["aaaabbbbccccdddd", RIGHT, RIGHT], tried                                   # a normal password is never sent to Google; sending and reading are both tried
assert dict(keys) == {"KEEP": "a b", "SMTP_PASS": RIGHT, "OWNER_EMAIL": "me@example.com", "SMTP_USER": "me@example.com"} and oct((T / ".env").stat().st_mode)[-3:] == "600", list(keys)
assert conf == "production: false   # one\nposting: true      # two\nyoutube_studio_upload: false  # three\n", conf
assert not any(x in said for x in (RIGHT, "aaaabbbb", "efgh", "normal password!")), "a password was shown"
print("ok  first time: wrong entries are asked again, only a password that works is kept, switches follow your answers")

code, said = run(["n", "y"])
assert code == 0 and "works already" in said and len(opened) == 1
assert "posting: false " in (T / "config" / "autopilot.yaml").read_text() and "youtube_studio_upload: true " in (T / "config" / "autopilot.yaml").read_text()
print("ok  second time: mail is not asked again")


def stop(_q=""):
    raise KeyboardInterrupt


for k in ("OWNER_EMAIL", "SMTP_USER", "SMTP_PASS"):
    os.environ.pop(k)
before = (T / ".env").read_text(); builtins.input = stop
with contextlib.redirect_stdout(io.StringIO()):
    assert S.main() == 1
assert (T / ".env").read_text() == before
print("PROVEN: Ctrl+C stops it and keeps everything as it was")
