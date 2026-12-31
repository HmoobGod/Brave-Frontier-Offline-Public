#!/usr/bin/env python3
"""CV131 (131018) Honor Summon. Run after the CV117, CV119 and CV130 patches.

Gate 1000 draws from a materials pool by category, allows 100 pulls in one request,
and every won quest run pays 450 Honor on top of the helper bonus."""
import pathlib
import sys

GACHA = "server/gimuserver/gme/handlers/Gacha.cpp"
ARCHIVE = "server/gimuserver/archive/GachaArchiver.cpp"
MISSION = "server/gimuserver/gme/handlers/Mission.cpp"
CACHE = "server/gimuserver/drogon/ServerCache.cpp"

CAPTION = ("<center>[<color=255:255:0>Honor Summon</color>]<br>"
           "Evolution units, EXP crystals,<br>Burst, Type and SP Frogs<center>")
DETAIL = ("<center>[<color=255:255:0>Rates</color>]<br>"
          "Evolution 35%  EXP 30%<br>Burst 15%  Type 12%  SP 8%<center>")


def ids(values):
    return ", ".join(str(v) for v in values)


ELEMENTS = range(1, 6)
EVOLUTION = [e * 10000 + u for e in ELEMENTS for u in (130, 131, 132, 133, 191)] + [
    10354, 20344, 30334, 40334, 50354, 50394, 60142, 60143, 60144, 60201, 60224, 60344,
    750122, 870034] + [800000 + e * 10000 + u for e in range(1, 7) for u in (34, 35)]
EXP = [e * 10000 + u for e in ELEMENTS for u in (202, 203, 204)] + [60132, 60133, 60134, 750006]
BURST = [10312, 10313, 10522, 750004]
TYPE = [730302, 730312, 730322, 730332, 730342, 730352, 730362]
SP = [750003]
# (percent, units): equal chance within a category.
POOL = [(35, EVOLUTION), (30, EXP), (15, BURST), (12, TYPE), (8, SP)]


def helper():
    rows = "".join(f"\t\t{{ {weight}, {{ {ids(units)} }} }},\n" for weight, units in POOL)
    return (
        "// CV131: the Honor Summon materials pool.\n"
        "constexpr uint32_t kHonorGate = 1000;\n"
        "constexpr uint32_t kHonorMaxPulls = 100;\n\n"
        "auto rollHonorPool(uint32_t count)\n"
        "{\n"
        "\tstruct Category { uint32_t weight; std::vector<uint32_t> units; };\n"
        "\tstatic const std::vector<Category> table = {\n" + rows + "\t};\n"
        "\t// Units this server's archive lacks are left out rather than failing the pull.\n"
        "\tstd::vector<Category> pool;\n"
        "\tuint32_t total = 0;\n"
        "\tfor (const auto& category : table)\n"
        "\t{\n"
        "\t\tCategory known{ category.weight, {} };\n"
        "\t\tfor (const auto unit : category.units)\n"
        "\t\t\tif (UnitArchiver::instance().contains(unit))\n"
        "\t\t\t\tknown.units.push_back(unit);\n"
        "\t\tif (known.units.empty())\n"
        "\t\t\tcontinue;\n"
        "\t\ttotal += known.weight;\n"
        "\t\tpool.push_back(std::move(known));\n"
        "\t}\n"
        "\tstd::vector<uint32_t> picked;\n"
        "\tfor (uint32_t pull = 0; pull < count && total; pull++)\n"
        "\t{\n"
        "\t\tauto roll = RandomUInt(1, total);\n"
        "\t\tfor (const auto& category : pool)\n"
        "\t\t{\n"
        "\t\t\tif (roll <= category.weight)\n"
        "\t\t\t{\n"
        "\t\t\t\tpicked.push_back(category.units[RandomUInt(1,\n"
        "\t\t\t\t\tstatic_cast<uint32_t>(category.units.size())) - 1]);\n"
        "\t\t\t\tbreak;\n"
        "\t\t\t}\n"
        "\t\t\troll -= category.weight;\n"
        "\t\t}\n"
        "\t}\n"
        "\treturn picked;\n"
        "}\n\n")


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Unexpected server source near: {old[:70]!r}")
    return s.replace(old, new)


def gacha(s):
    if "// CV131:" in s:
        raise ValueError("Already patched")
    s = once(s, "} // namespace\n\nHANDLEF(GachaAction)", helper() + "} // namespace\n\nHANDLEF(GachaAction)")
    s = once(s, "\tif (count > maxCount)\n",
             "\tif (count > (req.gacha_action_info.gacha_id == kHonorGate && maxCount > 1\n"
             "\t\t\t\t\t? kHonorMaxPulls : maxCount))\n")
    s = once(s, "const auto summonedUnits = GachaArchiver::instance().summonFrom(*gachaRecord, count);",
             "const auto summonedUnits = gachaId == kHonorGate\n"
             "\t\t? rollHonorPool(count)\n"
             "\t\t: GachaArchiver::instance().summonFrom(*gachaRecord, count);")
    if "#include <gimuserver/archive/UnitArchiver.hpp>" not in s:
        s = once(s, "#include <gimuserver/archive/MissionArchiver.hpp>\n",
                 "#include <gimuserver/archive/MissionArchiver.hpp>\n"
                 "#include <gimuserver/archive/UnitArchiver.hpp>\n#include <vector>\n")
    return s


def archive(s):
    old = "\tmst.detail_msg = record.detail_msg.value_or(gachaMst.detail_msg);\n"
    return once(s, old, old +
                "\tif (record.id == 1000) // CV131: the banner text names the new pool\n"
                "\t{\n"
                f'\t\tmst.caption_msg = "{CAPTION}";\n'
                f'\t\tmst.detail_msg = "{DETAIL}";\n'
                "\t}\n")


def mission(s):
    start = s.index("HANDLEF(MissionEnd)")
    end = s.index("HANDLEF(MissionStart)", start)
    body = s[start:end]
    header = ("\t\t\tauto loginInfo = std::move((co_await gme::getLoginInfo(transaction, identity)).nonEmpty());\n"
              "\t\t\tauto teamInfo = std::move((co_await gme::getTeamInfo(transaction, identity)).nonEmpty());")
    if "// CV119:" not in body or "// CV131:" in body:
        raise ValueError("Unexpected MissionEnd source")
    body = once(body, header,
                "\t\t\t// CV131: 450 Honor per won quest run, capped like the game's own balance.\n"
                "\t\t\tif (!missionLost)\n"
                "\t\t\t{\n"
                "\t\t\t\tco_await transaction->execSqlCoro(\n"
                '\t\t\t\t\t"UPDATE user_info SET friend_points = MIN(friend_points + 450, 999999)"\n'
                '\t\t\t\t\t" WHERE id = $1 AND gumi_user_id = $2;",\n'
                "\t\t\t\t\tidentity.userId, identity.gumiUserId);\n"
                "\t\t\t}\n\n" + header)
    return s[:start] + body + s[end:]


def banners(s):
    """The game data's Honor banner names gates 1001 and 17950, which the archive lacks, so the
    summon list drops it. Point it at gate 1000, or add one if no banner does."""
    old = ('m_gachaListRsp.gacha_categories = forge::LoadMst<GachaCategoryCache>'
           '(mstRoot, "gacha_category_mst.json").data;\n')
    return once(s, old, old +
        "\t\t{\n"
        "\t\t\t// CV131: make sure a summon banner opens the Honor Summon (gate 1000).\n"
        "\t\t\tauto& tiles = m_gachaListRsp.gacha_categories;\n"
        "\t\t\tbool honor = false;\n"
        "\t\t\tfor (auto& tile : tiles)\n"
        "\t\t\t{\n"
        '\t\t\t\tconst auto gates = "," + tile.gacha_id_list + ",";\n'
        '\t\t\t\tif (gates.find(",1001,") != gates.npos)\n'
        '\t\t\t\t\ttile.gacha_id_list = "1000";\n'
        '\t\t\t\thonor = honor || tile.gacha_id_list == "1000" || gates.find(",1000,") != gates.npos;\n'
        "\t\t\t}\n"
        "\t\t\tif (!honor && !tiles.empty())\n"
        "\t\t\t{\n"
        "\t\t\t\tauto tile = tiles.front();\n"
        "\t\t\t\ttile.id = 1310000;\n"
        '\t\t\t\ttile.img = "small_banner_03Honor.png";\n'
        "\t\t\t\ttile.disp_order = 5;\n"
        '\t\t\t\ttile.gacha_id_list = "1000";\n'
        "\t\t\t\ttiles.push_back(tile);\n"
        "\t\t\t}\n"
        "\t\t}\n")


def apply(root):
    root = pathlib.Path(root)
    done = {}
    for name, edit in ((GACHA, gacha), (ARCHIVE, archive), (MISSION, mission), (CACHE, banners)):
        done[name] = edit((root / name).read_text())
    for name, text in done.items():  # written only once every edit has matched
        (root / name).write_text(text)
    print("PASS CV131 server: Honor Summon pool, 100 pulls, 450 Honor per run")


if __name__ == "__main__":
    apply(sys.argv[1])
