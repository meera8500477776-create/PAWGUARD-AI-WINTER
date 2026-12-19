"""Create initial administrator interactively on trusted local machine."""
import getpass,secrets
from backend import main,auth

def run():
    main.init()
    auth.init_auth()
    with main.db() as c:
        if c.execute("SELECT 1 FROM users WHERE role='administrator'").fetchone():
            print("Administrator already exists; no changes made")
            return
    email=auth.email_key(input("Administrator email: "))
    password=getpass.getpass("Password (12-128 characters): ")
    if not 12<=len(password)<=128 or password!=getpass.getpass("Repeat password: "):
        raise SystemExit("Invalid password or mismatch")
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if c.execute("SELECT 1 FROM users WHERE role='administrator'").fetchone():
            raise SystemExit("Administrator already exists")
        c.execute("INSERT INTO users VALUES(?,?,?,?)",(secrets.token_hex(16),email,auth.password_hash(password),"administrator"))
    print("Administrator created")
if __name__=="__main__": run()
