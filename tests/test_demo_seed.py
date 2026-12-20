import sqlite3
import pytest
from backend import main, auth, community, adoption, donations
from backend.demo_seed import seed

def test_seed_idempotent_and_preserves_existing_data(tmp_path, monkeypatch):
    monkeypatch.setattr(main,"DB",tmp_path/"demo.db")
    main.init()
    auth.init_auth()
    community.init_community()
    adoption.init_pets()
    donations.init_donations()
    with main.db() as c:
        c.execute("INSERT INTO users VALUES(?,?,?,?)",("admin","admin@example.invalid","unused","administrator"))
        c.execute("INSERT INTO users VALUES(?,?,?,?)",("citizen","citizen@example.invalid","unused","citizen"))
        c.execute("INSERT INTO campaigns VALUES(?,?,?,?,1)",("existing","Existing","food",100))
        with pytest.raises(ValueError):
            seed(c,"citizen")
        seed(c,"admin")
        seed(c,"admin")
        assert c.execute("SELECT count(*) FROM shelters").fetchone()[0]==5
        assert c.execute("SELECT count(*) FROM adoption_listings").fetchone()[0]==5
        assert c.execute("SELECT count(*) FROM campaigns").fetchone()[0]==7
        assert c.execute("SELECT count(*) FROM users").fetchone()[0]==2
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
        assert c.execute("SELECT count(*) FROM missions WHERE status='completed'").fetchone()[0]==5
