#!/usr/bin/env python3
"""Exercise the exact refill SQL against real SQLite; original mission guard remains upstream."""
import sqlite3
import unittest
from patch_server import SQL

class Refill(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE user_info(id TEXT, gumi_user_id TEXT, energy INTEGER, energy_full_ts INTEGER, gems INTEGER, open_mission_serial INTEGER)")
        self.db.executemany("INSERT INTO user_info VALUES(?,?,?,?,?,?)",[("a","owner",99999,0,17,0),("a","other",25,99,21,0)])
        self.db.commit()
    def state(self):
        return self.db.execute("SELECT energy,energy_full_ts,gems,open_mission_serial FROM user_info WHERE gumi_user_id='owner'").fetchone()
    def start(self,serial,cost):
        self.db.execute("UPDATE user_info SET energy=energy-?,open_mission_serial=? WHERE gumi_user_id='owner'",(cost,serial))
        self.db.commit()
    def settle(self,serial,eligible=True,fail=False):
        # Model the existing upstream open-serial gate and transactional rollback.
        with self.db:
            if self.state()[3]!=serial: return
            self.db.execute("UPDATE user_info SET open_mission_serial=0 WHERE gumi_user_id='owner'")
            if eligible: self.db.execute(SQL,("a","owner"))
            if fail: raise RuntimeError("serialization failure")
    def test_consecutive_and_replay(self):
        for serial in range(1,51):
            self.start(serial,10)
            self.assertEqual(self.state(),(99989,0,17,serial))
            self.settle(serial)
            self.assertEqual(self.state(),(99999,0,17,0))
        self.start(51,20)
        self.settle(50)
        self.assertEqual(self.state(),(99979,0,17,51))
        self.settle(51)
        self.settle(51)
        self.assertEqual(self.state(),(99999,0,17,0))
        self.assertEqual(self.db.execute("SELECT energy FROM user_info WHERE gumi_user_id='other'").fetchone()[0],25)
    def test_failure_and_retry(self):
        self.start(1,12)
        with self.assertRaises(RuntimeError): self.settle(1,fail=True)
        self.assertEqual(self.state(),(99987,0,17,1))
        self.settle(1)
        self.assertEqual(self.state(),(99999,0,17,0))
    def test_overcap_and_no_cost(self):
        self.db.execute("UPDATE user_info SET energy=100100 WHERE gumi_user_id='owner'")
        self.db.commit()
        self.start(1,10)
        self.settle(1)
        self.assertEqual(self.state()[0],100090)
        self.start(2,0)
        self.settle(2,eligible=False)
        self.assertEqual(self.state()[0],100090)
    def test_abandoned_and_later_result(self):
        self.start(1,10)
        self.start(2,20)
        self.settle(1)
        self.assertEqual(self.state(),(99969,0,17,2))
        self.settle(2)
        self.assertEqual(self.state(),(99999,0,17,0))
    def test_persistent_reopen(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"save.sqlite"
            dest=sqlite3.connect(path)
            self.start(1,20)
            self.settle(1)
            self.db.backup(dest)
            dest.close()
            with sqlite3.connect(path) as reopened:
                self.assertEqual(reopened.execute("SELECT energy,gems FROM user_info WHERE gumi_user_id='owner'").fetchone(),(99999,17))
if __name__ == "__main__": unittest.main()
