#!/usr/bin/env python3
"""Run the exact gem SQL on real SQLite, with a model of the upstream one-result-per-battle guard."""
import sqlite3
import unittest
from patch_server import SQL

class Gem(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE user_info(id TEXT, gumi_user_id TEXT, gems INTEGER, open INTEGER)")
        self.db.executemany("INSERT INTO user_info VALUES(?,?,?,?)", [("a", "owner", 17, 0), ("a", "other", 3, 0)])
        self.db.commit()

    def gems(self, who="owner"):
        return self.db.execute("SELECT gems FROM user_info WHERE gumi_user_id=?", (who,)).fetchone()[0]

    def start(self, serial):
        with self.db:
            self.db.execute("UPDATE user_info SET open=? WHERE gumi_user_id='owner'", (serial,))

    def end(self, serial, won=True, fail=False):
        with self.db:
            if self.db.execute("SELECT open FROM user_info WHERE gumi_user_id='owner'").fetchone()[0] != serial:
                return
            self.db.execute("UPDATE user_info SET open=0 WHERE gumi_user_id='owner'")
            if won:
                self.db.execute(SQL, ("a", "owner"))
            if fail:
                raise RuntimeError("rollback")

    def test_every_win_once(self):
        for serial in range(1, 51):  # the same quest repeated
            self.start(serial)
            self.end(serial)
            self.end(serial)  # retried reply
        self.assertEqual(self.gems(), 67)
        self.assertEqual(self.gems("other"), 3)

    def test_loss_and_rollback(self):
        self.start(1)
        self.end(1, won=False)
        self.assertEqual(self.gems(), 17)
        self.start(2)
        with self.assertRaises(RuntimeError):
            self.end(2, fail=True)
        self.assertEqual(self.gems(), 17)
        self.end(2)
        self.assertEqual(self.gems(), 18)

if __name__ == "__main__":
    unittest.main()
