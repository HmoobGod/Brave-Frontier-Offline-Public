#!/usr/bin/env python3
"""CV117: refill only after the original server accepts a real energy-cost mission result."""
import hashlib
import pathlib
import sys

PIN = "61136864a69f71ef534405628bf41f886be52fee"
SQL = "UPDATE user_info SET energy = 99999, energy_full_ts = 0 WHERE id = $1 AND gumi_user_id = $2 AND energy < 99999;"
LOOKUP = "\tauto missionRecord = MissionArchiver::instance().lookup(missionId);\n"
HEADER = "\t\t\tauto loginInfo = std::move((co_await gme::getLoginInfo(transaction, identity)).nonEmpty());\n\t\t\tauto teamInfo = std::move((co_await gme::getTeamInfo(transaction, identity)).nonEmpty());"
def apply(raw):
    if hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != PIN:
        raise ValueError("Unexpected pinned Mission.cpp")
    s = raw.decode()
    start = s.index("HANDLEF(MissionEnd)")
    end = s.index("HANDLEF(MissionStart)", start)
    body = s[start:end]
    if body.count(LOOKUP) != 1 or body.count(HEADER) != 1:
        raise ValueError("Ambiguous mission settlement anchors")
    assert body.index("if (!settles)") < body.index("UPDATE user_info SET open_mission_id = 0") < body.index(HEADER)
    body = body.replace(LOOKUP, LOOKUP + "\tconst bool cv117EnergyMission = missionRecord && missionRecord->energy_cost > 0;\n")
    addition = (
        "\t\t\t// CV117: restore the offline reserve after a legitimate settled battle.\n"
        "\t\t\t// The existing open-serial guard excludes duplicate and superseded results.\n"
        "\t\t\t// No addition, no reward mutation, no change to the original start deduction.\n"
        "\t\t\tif (issuedSerial && cv117EnergyMission)\n"
        "\t\t\t{\n"
        "\t\t\t\tco_await transaction->execSqlCoro(\n"
        f'\t\t\t\t\t"{SQL}",\n'
        "\t\t\t\t\tidentity.userId, identity.gumiUserId);\n"
        "\t\t\t}\n\n"
    )
    body = body.replace(HEADER, addition + HEADER)
    return (s[:start]+body+s[end:]).encode()

if __name__ == "__main__":
    p = pathlib.Path(sys.argv[1]) / "server/gimuserver/gme/handlers/Mission.cpp"
    p.write_bytes(apply(p.read_bytes()))
    print("PASS CV117 pinned transactional settlement patch")
