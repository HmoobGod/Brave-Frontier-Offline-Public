#!/usr/bin/env python3
"""CV119: +1 gem for every won, settled quest, repeats included. Run after the CV117 patch."""
import pathlib
import sys

SQL = "UPDATE user_info SET gems = gems + 1 WHERE id = $1 AND gumi_user_id = $2;"
HEADER = "\t\t\tauto loginInfo = std::move((co_await gme::getLoginInfo(transaction, identity)).nonEmpty());\n\t\t\tauto teamInfo = std::move((co_await gme::getTeamInfo(transaction, identity)).nonEmpty());"

def apply(raw):
    s = raw.decode()
    start = s.index("HANDLEF(MissionEnd)")
    end = s.index("HANDLEF(MissionStart)", start)
    body = s[start:end]
    if "// CV117:" not in body or "// CV119:" in body or body.count(HEADER) != 1:
        raise ValueError("Unexpected MissionEnd source")
    # Must sit after the duplicate-result guard, and before the balance is read back.
    if not body.index("if (!settles)") < body.index("UPDATE user_info SET open_mission_id = 0") < body.index(HEADER):
        raise ValueError("Unexpected settlement order")
    addition = (
        "\t\t\t// CV119: one gem per won quest, inside the settlement transaction.\n"
        "\t\t\t// Losses pay nothing; a repeated result never reaches this line.\n"
        "\t\t\tif (!missionLost)\n"
        "\t\t\t{\n"
        "\t\t\t\tco_await transaction->execSqlCoro(\n"
        f'\t\t\t\t\t"{SQL}",\n'
        "\t\t\t\t\tidentity.userId, identity.gumiUserId);\n"
        "\t\t\t}\n\n"
    )
    body = body.replace(HEADER, addition + HEADER)
    return (s[:start] + body + s[end:]).encode()

if __name__ == "__main__":
    p = pathlib.Path(sys.argv[1]) / "server/gimuserver/gme/handlers/Mission.cpp"
    p.write_bytes(apply(p.read_bytes()))
    print("PASS CV119 gem-per-clear patch")
