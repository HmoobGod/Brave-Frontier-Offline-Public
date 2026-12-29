#!/usr/bin/env python3
"""CV130: hide the "pick a unit" summon banners. The game data has no layout file for the
picker screen, so opening one shows a DLC error and then crashes. Tickets are kept."""
import pathlib
import sys

OLD = '" WHERE user_id = $1 AND count >= 1 ORDER BY CAST(ticket_id AS INTEGER);",'
NEW = '" WHERE user_id = $1 AND 1 = 0 ORDER BY CAST(ticket_id AS INTEGER);",'

def apply(raw):
    s = raw.decode()
    if s.count(OLD) != 1 or "selectorGachaCategories(" not in s:
        raise ValueError("Unexpected SelectorBanners source")
    return s.replace(OLD, NEW).encode()

if __name__ == "__main__":
    p = pathlib.Path(sys.argv[1]) / "server/gimuserver/gme/common/SelectorBanners.hpp"
    p.write_bytes(apply(p.read_bytes()))
    print("PASS CV130 selector banners hidden")
