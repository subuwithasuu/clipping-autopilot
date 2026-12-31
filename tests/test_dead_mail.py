"""The mail server refuses (31 Dec 2026: Google had dropped the mail password). Posts, links and views must go on, and the mail must not be lost."""
import smtplib, sys, tempfile
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent)]
from core import db, mailer as M

T = Path(tempfile.mkdtemp()); c = db.open_db(T / "a.db"); M.OUTBOX, tries, up = T / "outbox", [], [False]
class Server:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def send_message(self, m):
        tries.append(m["Subject"])
        if "Big" in m["Subject"]: raise smtplib.SMTPServerDisconnected("Server not connected")
def smtp():
    if not up[0]:
        tries.append("refused"); raise smtplib.SMTPServerDisconnected("Connection unexpectedly closed")
    return Server()
M.route, M.smtp, M.owner = lambda: "smtp", smtp, lambda: "owner@example.com"
assert M.alert(c, "k1", "First", ["x"]) == "file" and M.unsent("k1").exists() and not db.rows(c, "SELECT key FROM mails")      # no error for the job that wanted to mail, and the mail is kept
assert M.alert(c, "k2", "Second", ["x"]) == "file" and tries == ["refused"]                                                 # one refused login, not one per mail: many lock the account
up[0] = True; M.DOWN[0] = 0
assert M.alert(c, "k1", "First", ["x"]) == "sent" and tries[-1] == "First" and not M.unsent("k1").exists() and M.alert(c, "k1", "First", ["x"]) == "again"
assert M.alert(c, "k3", "Big video", ["x"]) == "file" and M.alert(c, "k4", "Small", ["x"]) == "sent" and M.unsent("k3").exists()      # one mail that is too heavy does not hold back the others
print("PROVEN")
