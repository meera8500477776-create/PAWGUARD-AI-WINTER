"""Interactive local-only administrator password recovery."""
import getpass
from backend import main, auth

def run():
    main.init()
    auth.init_auth()
    print("Database:", main.DB.resolve())
    with main.db() as c:
        admins=c.execute("SELECT id,email FROM users WHERE role='administrator'").fetchall()
    if not admins:
        raise SystemExit("No administrator exists; use backend.create_admin")
    print("Existing administrator accounts:")
    for row in admins:
        print(row["email"])
    email=auth.email_key(input("Administrator email to reset: "))
    selected=next((row for row in admins if row["email"]==email),None)
    if selected is None:
        raise SystemExit("Administrator email not found")
    password=getpass.getpass("New password (12-128 characters): ")
    repeat=getpass.getpass("Repeat new password: ")
    if not 12<=len(password)<=128 or password!=repeat:
        raise SystemExit("Invalid password or mismatch")
    if input("Type RESET to confirm: ")!="RESET":
        raise SystemExit("Cancelled")
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if c.execute("UPDATE users SET password=? WHERE id=? AND email=? AND role='administrator'",(auth.password_hash(password),selected["id"],email)).rowcount!=1:
            raise SystemExit("Administrator changed; retry")
        c.execute("DELETE FROM sessions WHERE user_id=?",(selected["id"],))
    print("Administrator password reset. Previous sessions revoked.")
if __name__=="__main__":
    run()
