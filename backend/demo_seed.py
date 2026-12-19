"""Opt-in fictional community fixtures; never creates privileged accounts."""
import hashlib
from datetime import datetime, timezone

SHELTERS = [
    ("Miyapur",17.496,78.358,24),
    ("Kukatpally",17.484,78.414,32),
    ("Gachibowli",17.440,78.348,20),
    ("Secunderabad",17.439,78.498,28),
    ("Uppal",17.405,78.560,18),
]
CAMPAIGNS = [
    ("Winter blankets","blankets",12000),
    ("Community feeding","food",18000),
    ("Recovery supplies","recovery",25000),
    ("Warm shelter beds","shelter",30000),
    ("Puppy nutrition","food",9000),
    ("Rain protection","shelter",15000),
]
PETS = [("Milo","dog"),("Luna","cat"),("Bruno","dog"),("Misty","cat"),("Chikki","dog")]

def seed(c, owner):
    """Run inside a transaction after schema initialization, with existing admin."""
    if not c.execute("SELECT 1 FROM users WHERE id=? AND role='administrator'",(owner,)).fetchone():
        raise ValueError("Existing administrator required")
    now=datetime.now(timezone.utc).isoformat()
    for i,(area,lat,lon,capacity) in enumerate(SHELTERS):
        sid=f"demo-shelter-{i}"
        c.execute("INSERT INTO shelters VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING",
                  (sid,owner,f"DEMO - {area} animal care",lat,lon,capacity))
        name,species=PETS[i]
        rid,mid,aid,lid=(f"demo-{kind}-{i}" for kind in ("report","mission","admission","listing"))
        c.execute("INSERT INTO reports VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING",
                  (rid,species,"DEMO historical rescue; fictional record without photo evidence",lat+.008,lon+.008,now))
        c.execute("INSERT INTO missions VALUES(?,?,?,?,?) ON CONFLICT(id) DO NOTHING",
                  (mid,rid,sid,hashlib.sha256(mid.encode()).hexdigest(),"completed"))
        c.execute("INSERT INTO admissions VALUES(?,?,?,1) ON CONFLICT(id) DO NOTHING",(aid,sid,mid))
        c.execute("INSERT INTO adoption_listings VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING",
                  (lid,sid,aid,f"DEMO - {name}",f"Fictional {species} adoption scenario; no real animal transfer.","available"))
    for i,(title,category,goal) in enumerate(CAMPAIGNS):
        c.execute("INSERT INTO campaigns VALUES(?,?,?,?,1) ON CONFLICT(id) DO NOTHING",
                  (f"demo-campaign-{i}",f"DEMO - {title}",category,goal*100))

def run():
    from backend import main,auth,community,adoption,donations
    main.init()
    auth.init_auth()
    community.init_community()
    adoption.init_pets()
    donations.init_donations()
    with main.db() as c:
        c.execute("BEGIN IMMEDIATE")
        admin=c.execute("SELECT id FROM users WHERE role='administrator' ORDER BY id LIMIT 1").fetchone()
        if not admin:
            raise SystemExit("Create an administrator using python -m backend.create_admin first.")
        seed(c,admin["id"])
    print("Demo fixtures ready: 5 fictional shelters, 5 adoption listings, 6 simulated campaigns.")

if __name__=="__main__":
    run()
