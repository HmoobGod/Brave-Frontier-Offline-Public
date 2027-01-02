#!/usr/bin/env python3
"""CV131 (131018) Honor Summon. Run after the CV117, CV119 and CV130 patches.

Gate 1000 draws from a materials pool by category, allows 100 pulls in one request,
and every won quest run pays 450 Honor on top of the helper bonus."""
import pathlib
import sys

GACHA = "server/gimuserver/gme/handlers/Gacha.cpp"
ARCHIVE = "server/gimuserver/archive/GachaArchiver.cpp"
MISSION = "server/gimuserver/gme/handlers/Mission.cpp"
EVENT = "server/gimuserver/gme/handlers/DungeonEventUpdate.cpp"
CACHE = "server/gimuserver/drogon/ServerCache.cpp"
KEYS = "server/gimuserver/gme/handlers/DungeonKey.cpp"
PICK = "server/gimuserver/gme/handlers/UnitSelectorGachaTicket.cpp"
USERINFO = "server/gimuserver/gme/handlers/UserInfo.cpp"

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


FOLDERS = r"""		{
			// CV131: Vortex folders. A folder is an area that other areas name as their parent.
			const auto areaOfMission = [this](const int32_t mission) -> int32_t {
				for (const auto& dungeon : m_dungeonMst)
				{
					const auto it = m_missionsByDungeon.find(dungeon.dungeon_id);
					if (it != m_missionsByDungeon.end()
						&& std::find(it->second.begin(), it->second.end(), mission) != it->second.end())
						return dungeon.area_id;
				}
				return 0;
			};
			const auto folder = [this](const int32_t id, const char* name, const char* art,
				const int32_t order, const std::set<int32_t>& wanted) {
				const AreaMst* seasons = nullptr;
				for (const auto& area : m_areaMst)
				{
					if (area.area_id == id)
						return;
					if (area.area_id == 100005)
						seasons = &area;
				}
				std::vector<size_t> children;
				for (size_t i = 0; i < m_areaMst.size(); ++i)
				{
					const auto& area = m_areaMst[i];
					const auto& parent = area.parent_area_id;
					if (wanted.contains(area.area_id) && area.land_id == kVortexLandId
						&& (!parent || parent->empty() || *parent == "0"))
						children.push_back(i);
				}
				if (!seasons || children.size() < 2)
					return;
				auto tile = *seasons;
				tile.area_id = id;
				tile.name = name;
				tile.description = name;
				tile.plate_img = art;
				tile.display_order = order;
				tile.need_mission_id.clear();
				for (const auto i : children)
					m_areaMst[i].parent_area_id = std::to_string(id);
				m_areaMst.push_back(tile);
				LOG_INFO << "CV131: Vortex folder " << name << " holds " << children.size() << " areas";
			};
			folder(131001, "Farming", "cv131_folder_v4_farming.png", 99999,
				{ kParadeGardenAreaId, 100001, areaOfMission(100000), areaOfMission(100310) });
			folder(131002, "Power-Up Paradise", "cv131_folder_v4_paradise.png", 9800,
				{ 101420, 102610, 102650, 102710 });
			folder(131003, "Collaborations", "cv131_folder_v4_collab.png", 9700,
				{ 104000, 103900, 103400, 105900 });
		}
"""


def folders(s):
    old = 'm_dungeonMst = forge::LoadMst<DungeonMstCache>(mstRoot, "dungeon_mst.json").data;\n'
    return once(s, old, old + FOLDERS)


def area_refresh(s):
    """The game reloads its saved area table at every start, over the one sent at login.
    Send the server's table again with the event info the home screen asks for."""
    old = '    LOG_INFO << "UpdateEventInfo: " << json;\n    co_return HandleResult::success("{}");\n'
    s = once(s, old,
        '    LOG_INFO << "UpdateEventInfo: " << json;\n'
        '    const std::string pick = co_await gme::cv131AppPick(std::string(json));\n'
        '    std::string areas;\n'
        '    if (const auto error = glz::write_json(theServer()->cache().clientAreaMst(), areas); error)\n'
        '        co_return HandleResult::success(pick.empty() ? std::string("{}") : pick);\n'
        '    if (pick.size() > 2)\n'
        '        co_return HandleResult::success(pick.substr(0, pick.size() - 1) + ",\\"3SG2wX0R\\":" + areas + "}");\n'
        '    co_return HandleResult::success("{\\"3SG2wX0R\\":" + areas + "}");\n')
    anchor = "HANDLEF(UpdateEventInfo)"
    return once(s, anchor, "namespace gme { drogon::Task<std::string> cv131AppPick(std::string json); }\n\n" + anchor)


# App selector picker: the game's own picker screens have no layout files, so the app draws one.
APP_PICK = r'''
// CV131: the app's selector picker.  The app leaves "ticket unit type" in save/cv131_pick.txt
// and asks the game to refresh; this runs on that request, so the unit arrives at once.
namespace
{
std::string cv131Clean(std::string text)
{
	for (auto& c : text)
		if (c == '\t' || c == '\n' || c == '\r') c = ' ';
	return text;
}
} // namespace

namespace gme
{
drogon::Task<std::string> cv131AppPick(std::string json)
{
	std::string reply;
	try
	{
		SelectorReq req{};
		if (const auto& ec = glz::read<glz::opts{ .error_on_unknown_keys = false }>(req, json); ec)
			co_return reply;
		const auto identity = (co_await gme::getUserIdentity(theDb(), req.login_info)).nonEmpty();

		std::string dir;
		const auto files = co_await theDb()->execSqlCoro("PRAGMA database_list;");
		for (const auto& row : files)
			if (row["name"].as<std::string>() == "main")
				dir = row["file"].as<std::string>();
		const auto slash = dir.find_last_of('/');
		if (slash == std::string::npos)
			co_return reply;
		dir.resize(slash + 1);

		auto selectors = theServer()->cache().unitSelectorGacha();
		gme::applyWeeklySelector(selectors);

		// Once: one of every selector ticket, so there is something to pick with.
		co_await theDb()->execSqlCoro("CREATE TABLE IF NOT EXISTS cv131_app (key TEXT PRIMARY KEY);");
		{
			auto transaction = co_await gme::newTransaction(theDb());
			const auto first = co_await transaction->execSqlCoro(
				"INSERT INTO cv131_app (key) VALUES ('tickets:' || $1) ON CONFLICT(key) DO NOTHING RETURNING key;",
				identity.userId);
			if (!first.empty())
				for (const auto& selector : selectors)
					co_await transaction->execSqlCoro(
						"INSERT INTO user_selector_tickets (user_id, ticket_id, count) VALUES ($1, $2, 1)"
						" ON CONFLICT(user_id, ticket_id) DO UPDATE SET count = count + 1;",
						identity.userId, std::to_string(selector.selector_id));
		}

		uint32_t ticket = 0, unit = 0, type = 0;
		{
			std::ifstream in(dir + "cv131_pick.txt");
			if (in)
				in >> ticket >> unit >> type;
		}
		std::remove((dir + "cv131_pick.txt").c_str());
		std::string outcome;
		if (ticket && unit)
		{
			if (type < 1 || type > kMaxPickableUnitType)
				type = 1;
			if (const auto* offer = gme::unitPickOffer(ticket))
			{
				const auto result = co_await redeemUnitPick(*offer, identity, unit, type);
				if (!result.isError())
				{
					reply = result.successJson;
					outcome = "ok";
				}
				else
					outcome = "no\tYou need 50 gems, and the Unit Pick works once.";
			}
			else
			{
				const auto sel = std::find_if(selectors.begin(), selectors.end(),
					[ticket](const UnitSelectorGachaMst& s)
					{ return static_cast<uint32_t>(s.selector_id) == ticket; });
				if (sel == selectors.end() || std::find(sel->unit_pool.begin(), sel->unit_pool.end(),
						static_cast<int32_t>(unit)) == sel->unit_pool.end())
					outcome = "no\tThat unit is not in this ticket.";
				else
				{
					auto transaction = co_await gme::newTransaction(theDb());
					try
					{
						const auto spent = co_await transaction->execSqlCoro(
							"UPDATE user_selector_tickets SET count = count - 1"
							" WHERE user_id = $1 AND ticket_id = $2 AND count >= 1 RETURNING count;",
							identity.userId, std::to_string(ticket));
						if (spent.empty())
						{
							transaction->rollback();
							outcome = "no\tYou have no ticket left for that one.";
						}
						else
						{
							auto resp = co_await grantPick(transaction, identity, unit, type);
							co_await gme::addUnitPickTickets(transaction, identity, *resp.selector_ticket_info);
							std::string buffer;
							if (const auto& ec = glz::write_json(resp, buffer); ec)
								throw std::runtime_error("serialize");
							reply = std::move(buffer);
							outcome = "ok";
						}
					}
					catch (...)
					{
						transaction->rollback();
						throw;
					}
				}
			}
			std::ofstream(dir + "cv131_pick_result.txt", std::ios::trunc) << outcome;
		}

		// What the app lists: ticket, title, gem cost, unit, unit name.
		std::map<int32_t, std::string> names;
		for (const auto& mst : theServer()->cache().unitMst())
			names[static_cast<int32_t>(mst.id)] = mst.unit_name;
		std::ofstream out(dir + "cv131_selectors.tmp", std::ios::trunc);
		const auto list = [&](int64_t id, const std::string& title, int32_t cost, const auto& pool)
		{
			for (const auto member : pool)
			{
				const auto name = names.find(static_cast<int32_t>(member));
				if (name != names.end())
					out << id << '\t' << cv131Clean(title) << '\t' << cost << '\t' << member
						<< '\t' << cv131Clean(name->second) << '\n';
			}
		};
		const auto held = co_await theDb()->execSqlCoro(
			"SELECT ticket_id FROM user_selector_tickets WHERE user_id = $1 AND count >= 1;", identity.userId);
		for (const auto& selector : selectors)
			for (const auto& row : held)
				if (row["ticket_id"].as<std::string>() == std::to_string(selector.selector_id))
					list(selector.selector_id, selector.name, 0, selector.unit_pool);
		if (!(co_await gme::unitPickUsed(theDb(), identity)))
			for (int32_t id = 9001; id <= 9024; ++id)
				if (const auto* offer = gme::unitPickOffer(id))
					list(id, "Unit Pick: " + offer->label, gme::kUnitPickPrice, offer->pool);
		out.close();
		std::rename((dir + "cv131_selectors.tmp").c_str(), (dir + "cv131_selectors.tsv").c_str());
	}
	catch (const std::exception& e)
	{
		LOG_ERROR << "CV131 app pick: " << e.what();
	}
	catch (...)
	{
		LOG_ERROR << "CV131 app pick failed";
	}
	co_return reply;
}
} // namespace gme
'''


def app_pick(s):
    anchor = "HANDLEF(UnitSelectorGachaTicket)"
    if anchor not in s or "redeemUnitPick(" not in s:
        raise ValueError("Unexpected selector handler")
    s = once(s, "#include <algorithm>\n", "#include <algorithm>\n#include <cstdio>\n#include <fstream>\n#include <map>\n")
    return s + APP_PICK


def pick_tiles(s):
    """The game's picker screen has no layout file and crashes, so no rail tile may lead to a
    selector gate (the app has its own picker). Runs on the finished reply."""
    start = s.index("co_await gme::addUnitPick(")
    anchor = "const auto& ec2 = glz::write_json(resp, buffer);"
    at = s.index(anchor, start)
    s = s[:at] + NO_PICKER + s[at:]
    return once(s, "#include <algorithm>\n", "#include <algorithm>\n#include <set>\n")


NO_PICKER = r'''// CV131: drop selector gates from the rail, and tiles left with none.
	{
		std::set<std::string> blocked;
		for (const auto& selector : resp.unit_selector_gacha)
			blocked.insert(std::to_string(selector.gacha_id));
		for (auto& tile : resp.gacha_categories)
		{
			std::string kept;
			for (size_t from = 0; from <= tile.gacha_id_list.size();)
			{
				auto to = tile.gacha_id_list.find(',', from);
				if (to == std::string::npos)
					to = tile.gacha_id_list.size();
				const auto id = tile.gacha_id_list.substr(from, to - from);
				if (!id.empty() && !blocked.contains(id))
					kept += (kept.empty() ? "" : ",") + id;
				from = to + 1;
			}
			tile.gacha_id_list = kept;
		}
		std::erase_if(resp.gacha_categories, [](const auto& tile) { return tile.gacha_id_list.empty(); });
	}
	'''


def keys(s):
    """Unlimited parade keys: every read tops each key back up to its own maximum."""
    anchor = "// Derived, never stored"
    return once(s, anchor, "row.possession = static_cast<uint32_t>(key.possession_limit); // CV131: unlimited keys\n\n\t\t" + anchor)


def speed(s):
    """Fast forward on every quest: the client hides it only for listed missions.
    One dummy row, because this client mishandles some empty lists."""
    start = s.index("m_userrsp.excluded_dungeon_missions = forge::LoadMst")
    end = s.index(";", start) + 1
    return s[:end] + "\n\t\tm_userrsp.excluded_dungeon_missions.assign(1, {}); // CV131: fast forward everywhere" + s[end:]


def parades(s):
    """Golden God chances in the Jewel parades; Mega Metal Parade ends on a lone Rainbow Crystal."""
    anchor = "\tMissionStartResp resp{};"
    code = """\t// CV131: parade extras, applied after every other roll and capture rule.
\t{
\t\tconst uint32_t mission = req.start_info.mission_id;
\t\tconst uint32_t golden = mission == 100650 ? 10 : mission == 100651 ? 30 : mission == 100652 ? 100 : 0;
\t\tif (!missionRecord->stages.empty() && !missionRecord->stages.back().battle_monsters.empty())
\t\t{
\t\t\tauto& boss = missionRecord->stages.back().battle_monsters;
\t\t\tsize_t at = 0;
\t\t\twhile (at < boss.size() && boss[at].unit_id != 50134)
\t\t\t\t++at;
\t\t\tif (golden && at == boss.size() && UnitArchiver::instance().contains(50134) && RandomUInt(1, 100) <= golden)
\t\t\t{
\t\t\t\tat = 0;
\t\t\t\tauto& god = boss.front();
\t\t\t\tgod.id = 54851;
\t\t\t\tgod.name = "Golden God";
\t\t\t\tgod.unit_id = god.unit_drop_id = 50134;
\t\t\t\tgod.hp = 300;
\t\t\t\tgod.unit_drop_level = 1;
\t\t\t\tgod.unit_drop_chance = 60;
\t\t\t\tgod.zel_max_drop = 10000;
\t\t\t}
\t\t\tif (golden && at < boss.size())
\t\t\t{
\t\t\t\t// Golden God stands in the middle and is the only catch in this battle.
\t\t\t\tstd::swap(boss.front(), boss[at]);
\t\t\t\tconst char* spots[] = { "180:302", "120:248", "96:352" };
\t\t\t\tfor (size_t i = 0; i < boss.size() && i < 3; ++i)
\t\t\t\t\tboss[i].position = spots[i];
\t\t\t\tfor (size_t i = 1; i < boss.size(); ++i)
\t\t\t\t\tboss[i].unit_drop_chance = 0;
\t\t\t}
\t\t\tif (mission == 100614 && UnitArchiver::instance().contains(750006))
\t\t\t{
\t\t\t\tauto crystal = boss.front();
\t\t\t\tcrystal.id = 9750006;
\t\t\t\tcrystal.name = "Rainbow Crystal";
\t\t\t\tcrystal.unit_id = crystal.unit_drop_id = 750006;
\t\t\t\tcrystal.position = "180:302";
\t\t\t\tcrystal.unit_drop_level = 1;
\t\t\t\tcrystal.unit_drop_chance = 100;
\t\t\t\tboss.clear();
\t\t\t\tboss.push_back(std::move(crystal));
\t\t\t}
\t\t}
\t}

"""
    return once(s, anchor, code + anchor)


def apply(root):
    root = pathlib.Path(root)
    done = {}
    for name, edit in ((GACHA, gacha), (ARCHIVE, archive), (MISSION, lambda s: parades(mission(s))), (CACHE, lambda s: speed(folders(banners(s)))), (EVENT, area_refresh), (KEYS, keys),
                       (PICK, app_pick), (USERINFO, pick_tiles), (GACHA, pick_tiles)):
        done[name] = edit(done[name] if name in done else (root / name).read_text())
    for name, text in done.items():  # written only once every edit has matched
        (root / name).write_text(text)
    print("PASS CV131 server: Honor Summon pool, 100 pulls, 450 Honor per run")


if __name__ == "__main__":
    apply(sys.argv[1])
