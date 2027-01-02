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


FRIENDS = "server/gimuserver/gme/common/Friends.cpp"
FRIENDS_H = "server/gimuserver/gme/common/Friends.hpp"
FRIEND_GET = "server/gimuserver/gme/handlers/FriendGet.cpp"


def shuffle_state(s):
    return once(s, "std::vector<SphereRow> g_spheres;\n",
        "std::vector<SphereRow> g_spheres;\n" + r'''
// CV131: helpers are redrawn on every list reload. The one last taken on a quest stays,
// so Quest Repeat can keep it.
std::atomic<uint32_t> g_shuffle{ std::random_device{}() };
std::mutex g_pinLock;
std::string g_pinnedId;
int32_t g_pinnedBase = 0;
std::map<std::string, int32_t> g_shownBase;
''')


def friends(s):
    s = shuffle_state(s)
    s = once(s, "#include <algorithm>\n",
             "#include <algorithm>\n#include <atomic>\n#include <map>\n#include <mutex>\n")
    s = once(s, "const std::vector<DevFriend>& devFriends()\n",
        r'''void reshuffleHelpers()
{
	++g_shuffle;
}

void pinHelper(const std::string& helperId)
{
	std::lock_guard<std::mutex> lock(g_pinLock);
	const auto shown = g_shownBase.find(helperId);
	g_pinnedId = helperId;
	g_pinnedBase = shown == g_shownBase.end() ? 0 : shown->second;
}

const std::vector<DevFriend>& devFriends()
''')
    # The seeded AI friends change units too. Nothing is written to the save.
    s = once(s, "\t\t// STALE: this friend's species cannot reach",
        r'''		// CV131: the computer-run friends field a new unit after each reshuffle.
		if (entry.is_dev == 0 && entry.friend_id.rfind("DCF", 0) == 0 && !g_chainBases.empty())
		{
			std::lock_guard<std::mutex> lock(g_pinLock);
			int32_t base = entry.friend_id == g_pinnedId ? g_pinnedBase : 0;
			std::seed_seq seed{ static_cast<uint32_t>(std::hash<std::string>{}(entry.friend_id)),
								g_shuffle.load() };
			std::mt19937 rng(seed);
			std::uniform_int_distribution<size_t> pick(0, g_chainBases.size() - 1);
			for (int32_t tries = 0; base == 0 && tries < 400; ++tries)
			{
				const auto candidate = g_chainBases[pick(rng)];
				if (chainTopRarity(candidate) >= std::max(5, bestRarity)
					&& std::none_of(roster.begin(), roster.end(),
						[candidate](const FriendRow& r) { return r.base_unit_id == candidate; }))
					base = candidate;
			}
			if (const auto unit = base ? archivedUnit(base) : std::nullopt)
			{
				entry.base_unit_id = base;
				entry.handle_name = unit->name;
				g_shownBase[entry.friend_id] = base;
			}
		}

		// STALE: this friend's species cannot reach''')
    # The other Summoners.
    s = once(s, "static_cast<uint32_t>(std::hash<std::string>{}(day)) };\n\tstd::mt19937 rng(seed);\n\tstd::uniform_int_distribution<size_t> pick(0, g_chainBases.size() - 1);\n",
        "static_cast<uint32_t>(std::hash<std::string>{}(day)), g_shuffle.load() };\n"
        "\tstd::mt19937 rng(seed);\n\tstd::uniform_int_distribution<size_t> pick(0, g_chainBases.size() - 1);\n" + r'''
	{
		std::lock_guard<std::mutex> lock(g_pinLock);
		const auto base = strangerChainBase(g_pinnedId);
		if (base != 0 && std::find(claimed.begin(), claimed.end(), base) == claimed.end())
			if (const auto unit = archivedUnit(base))
				out.push_back(FriendRow{ g_pinnedId, unit->name, base, 0, 0 });
	}
''')
    return strongest(s)


def friends_header(s):
    s = unit_fields(s)
    return once(s, "const std::vector<DevFriend>& devFriends();\n",
        "const std::vector<DevFriend>& devFriends();\n\n"
        "/*! CV131: redraw the computer-run helpers, keeping the pinned one. */\n"
        "void reshuffleHelpers();\nvoid pinHelper(const std::string& helperId);\n")


def friend_get(s):
    s = helper_cards(s)
    s = once(s, "#include <gimuserver/gme/common/Friends.hpp>\n",
             "#include <gimuserver/gme/common/Friends.hpp>\n#include <gimuserver/gme/common/ExtraSkills.hpp>\n")
    return once(s, "    ::FriendGetResp resp{};\n\n    // THE ROSTER",
                "    ::FriendGetResp resp{};\n    gme::reshuffleHelpers(); // CV131\n\n    // THE ROSTER")


def pin(s):
    return once(s, "\tif ((co_await gme::helperLeader(theDb(), identity, helperId)).unit_id != 0)\n\t\tco_return helperId;\n",
                "\tif ((co_await gme::helperLeader(theDb(), identity, helperId)).unit_id != 0)\n\t{\n"
                "\t\tgme::pinHelper(helperId); // CV131\n\t\tco_return helperId;\n\t}\n")


def strongest(s):
    """Computer-run helpers at their best; the first AI friend is a farming leader."""
    s = once(s, "#include <algorithm>\n",
             "#include <gimuserver/gme/common/ExtraSkills.hpp>\n"
             "#include <gimuserver/gme/common/OmniPlus.hpp>\n"
             "#include <gimuserver/gme/common/FeSkills.hpp>\n#include <tuple>\n#include <algorithm>\n")
    s = once(s, "out.unit_id = chainFormAtRarity(row.base_unit_id, peak.rarity);",
             "out.unit_id = chainFormAtRarity(row.base_unit_id, chainTopRarity(row.base_unit_id));")
    start = s.index("\t// A level near the player's, decided once")
    end = s.index("\tconst auto maxLv = std::max(mst->max_lv, 1);", start)
    s = s[:start] + "\tout.level = std::max(mst->max_lv, 1); // CV131: max level\n\n" + s[end:]
    s = once(s, "\tout.sbb_lvl = out.sbb_id != 0 ? 10 : 0;\n",
             "\tout.sbb_lvl = out.sbb_id != 0 ? 10 : 0;\n" + r"""
	// CV131: full imps, and Omni+3 with its raised caps for omni units.
	out.omni = mst->rarity >= 8 ? kOmniPlusMaxLevel : 0;
	const auto bonus = omniImpBonus(mst->cost, out.omni);
	for (size_t i = 0; i < 4; ++i)
		out.imp[i] = (i < mst->param_max.size() ? mst->param_max[i] : 0) + bonus[i];
""")
    s = once(s, "\tout.level = std::clamp(peak.level + jitter(rng), 1, maxLv);\n\n", "")
    # Only chains that end in an omni form, so every drawn helper can be Omni+3.
    s = once(s, "chainTopRarity(candidate) >= std::max(5, bestRarity)", "chainTopRarity(candidate) >= 8")
    s = once(s, "if (chainTopRarity(base) < peak.rarity)\n\t\t\tcontinue;", "if (chainTopRarity(base) < 8)\n\t\t\tcontinue;")
    # The farming friend: Doombringer Azurai with Fairy Fate and Yue'yuan, listed first.
    s = once(s, "\t\t// CV131: the computer-run friends field a new unit after each reshuffle.\n\t\tif (",
             r"""		if (entry.friend_id == "DCF00001")
		{
			if (const auto unit = archivedUnit(830118))
			{
				entry.base_unit_id = 830115; // Zeruiah line
				entry.handle_name = "Farm - " + unit->name;
				entry.favorite = 1;
				// Farming spheres, found by name in the item table.  Two spheres
				// of the same type cannot be worn together.
				const auto& items = theServer()->cache().itemMst();
				int32_t firstType = 0;
				const auto wear = [&](std::initializer_list<const char*> names) {
					for (const char* name : names)
						for (const auto& item : items)
							if (item.sphere_type > 0 && item.sphere_type != firstType && item.name == name)
							{
								if (firstType == 0) firstType = item.sphere_type;
								return static_cast<int32_t>(item.id);
							}
					return 0;
				};
				if (const auto id = wear({ "Fairy Fate", "Stroke of Luck", "Fairy Fortune" })) entry.sphere_1 = id;
				if (const auto id = wear({ "Yue'yuan", "Stroke of Luck", "Lucky Crescent" })) entry.sphere_2 = id;
				LOG_INFO << "Friends: farm spheres " << entry.sphere_1 << " / " << entry.sphere_2;
			}
		}

		// CV131: the computer-run friends field a new unit after each reshuffle.
		if (entry.friend_id != "DCF00001" && """)
    fields = "".join(f"\t\tfi.ext_{n:<5} = unit.imp[{i}];\n" for i, n in enumerate(("hp", "atk", "def", "heal")))
    return once(s, "\t\tfi.base_heal       = unit.base_rec;\n",
                "\t\tfi.base_heal       = unit.base_rec;\n" + fields)


def unit_fields(s):
    return once(s, "\tint32_t sbb_lvl = 1;\n};", "\tint32_t sbb_lvl = 1;\n\tint32_t omni = 0;\n\tint32_t imp[4] = { 0, 0, 0, 0 };\n\tstd::string fe;\n};")


def helper_cards(s):
    old = [line for line in s.splitlines() if line.strip().startswith("ri.base_heal") and "unit.base_rec" in line]
    if len(old) != 2:
        raise ValueError("Unexpected helper cards")
    for line in set(old):
        pad = line[:len(line) - len(line.lstrip())]
        extra = "".join(f"\n{pad}ri.ext_{n} = unit.imp[{i}];" for i, n in enumerate(("hp", "atk", "def", "heal")))
        extra += f"\n{pad}ri.omni_level = unit.omni;"
        extra += f"\n{pad}ri.fe_skill_info = unit.fe;"
        extra += f"\n{pad}ri.extra_passive_skill_id = gme::unitOwnExtraSkill(static_cast<uint32_t>(unit.unit_id));"
        s = s.replace(line, line + extra)
    return s


def helper_gear(s):
    """Helpers arrive with SP bought, Mark of Spire and a second strong sphere."""
    s = once(s, "FriendUnit friendUnitFor(const FriendRow& row, const PlayerPeak& peak)\n{", r"""// CV131: the unit's SP (100, plus what Omni+ grants) from its own list.  No per-unit community builds are
// available, so the usual order is used: all parameters, spark, ailment negation,
// then the rest of the list in its own order.
static std::string helperEnhancements(int32_t unitId, int32_t budget)
{
	const auto& cache = theServer()->cache();
	std::vector<std::pair<int, const UnitFeSkillMst*>> nodes;
	for (const auto& node : cache.unitFeSkillMst())
	{
		if (node.unit_id != unitId)
			continue;
		int rank = 3; // by the skill's passive codes: 1 stats, 31 spark, 4 ailments
		for (const auto& skill : cache.feSkillMst())
			if (skill.id == node.skill_id)
			{
				const auto effect = skill.effect_type.substr(0, skill.effect_type.find('@'));
				const auto process = skill.process_type.substr(0, skill.process_type.find('@'));
				if (effect == "1" && process == "1") rank = 0;
				else if (effect == "1" && process == "31") rank = 1;
				else if (effect == "1" && process == "4") rank = 2;
				break;
			}
		nodes.emplace_back(rank, &node);
	}
	std::sort(nodes.begin(), nodes.end(), [](const auto& a, const auto& b) {
		return std::tie(a.first, a.second->category_id, a.second->display_order)
			< std::tie(b.first, b.second->category_id, b.second->display_order);
	});
	gme::FeSkillSet bought;
	int32_t left = budget;
	for (bool again = true; again;)
	{
		again = false;
		for (const auto& [rank, node] : nodes)
		{
			const auto id = std::to_string(node->skill_id);
			if (bought.has(id))
				continue;
			bool ready = true; // "1@skill" entries: that skill must already be owned
			if (!node->term_skill.empty() && node->term_skill != "0")
				for (const auto& term : gme::FeSkillSet::split(node->term_skill, '/'))
				{
					const auto fields = gme::FeSkillSet::split(term, '@');
					if (fields.size() == 2 && fields[0] == "1" && !bought.has(fields[1]))
						ready = false;
				}
			if (!ready)
				continue;
			for (const auto& skill : cache.feSkillMst())
				if (skill.id == node->skill_id && skill.need_bp <= left)
				{
					left -= skill.need_bp;
					bought.add(std::to_string(node->category_id), id);
					again = true;
					break;
				}
			if (again)
				break;
		}
	}
	return bought.str();
}

FriendUnit friendUnitFor(const FriendRow& row, const PlayerPeak& peak)
{""")
    # The farm friend's SP is the player's own choice.
    s = once(s, "\t\tout.imp[i] = (i < mst->param_max.size() ? mst->param_max[i] : 0) + bonus[i];\n",
             "\t\tout.imp[i] = (i < mst->param_max.size() ? mst->param_max[i] : 0) + bonus[i];\n"
             "\tif (out.omni > 0 && row.friend_id != \"DCF00001\")\n\t\tout.fe = helperEnhancements(out.unit_id, 100 + omniSpStep(mst->cost, 1)"
             " + omniSpStep(mst->cost, 2) + omniSpStep(mst->cost, 3));\n"
             "\telse if (out.unit_id == 830118 && row.friend_id == \"DCF00001\")\n\t\tout.fe = \"1@750003:620000/7@1000010049/8@7020001/11@1000010050:1000010051:1000010150:1000010054\"; // CV131: the player's picks\n")
    # Mark of Spire plus a second sphere of another type, found by name.
    start = s.index("FriendSpheres rollFriendSpheres(const std::string& seedKey, int32_t maxRarity)\n{")
    end = s.index("\n\treturn out;\n}\n", start)
    s = s[:end] + r"""
	{ // CV131
		const auto& items = theServer()->cache().itemMst();
		const auto named = [&items](const char* name) {
			for (const auto& item : items)
				if (item.sphere_type > 0 && item.name == name)
					return static_cast<int32_t>(item.id);
			return 0;
		};
		const auto mark = named("Mark of Spire");
		const char* const strong[] = { "Formless Chroma", "Ortus" };
		auto other = named(strong[std::hash<std::string>{}(seedKey) % 2]);
		if (other == 0) other = named("Formless Chroma");
		if (other == 0) other = named("Ortus");
		if (mark != 0 && other != 0)
		{
			out.first = mark;
			out.second = other;
		}
		else
			LOG_WARN << "Friends: helper spheres not in the item table " << mark << " / " << other;
	}
""" + s[end:]
    return once(s, "co_return HelperLeader{ friendUnitFor(FriendRow{ helperId, {}, base }, peak).unit_id, {} };",
                "const auto lent = friendUnitFor(FriendRow{ helperId, {}, base }, peak);\n"
                "\tco_return HelperLeader{ lent.unit_id, lent.fe };")


def craft_caps(s):
    """Once-only sphere recipes can be crafted again (the client does the same in
    cv131_go.inc).  Only Memory Fragment, Toy Medal and summoner gear keep the cap."""
    return once(s, "if (recipe->required_material_amount > 0)\n",
                "if (recipe->required_material_amount > 0 // CV131\n"
                "\t\t\t\t&& (order.recipeId == 8 || order.recipeId == 13\n"
                "\t\t\t\t\t|| (order.recipeId >= 100021 && order.recipeId <= 100038)))\n")


def sp_prices(s):
    """The user's SP prices for Zeruiah's options, and 10 points for her item drop
    (the client makes the same changes in cv131_go.inc)."""
    load = 'm_feSkillMst = forge::LoadMst<FeSkillMstCache>(mstRoot, "fe_skill_mst.json").data;\n'
    return once(s, load, load + r"""		for (auto& skill : m_feSkillMst) // CV131
		{
			if (skill.id == 750003 || skill.id == 620000) skill.need_bp = 5;
			else if (skill.id == 1000010054 || skill.id == 1000010051) skill.need_bp = 20;
			else if (skill.id == 1000010150) skill.need_bp = 10;
			else if (skill.id == 1000010049) skill.process_param = "0,0,10,0,0";
		}
""")


def farm_buff(s):
    """Clearing with the farming friend, or with her as own leader, pays +200% EXP,
    +70% Zel and Karma, +25% items (once, even with both)."""
    s = once(s, "const auto rewardZel = req.battle_result.zel + (payClear ? missionRecord->zel : 0);",
             "// CV131: her farm bonus, from the farm friend or from the player's own as leader.\n"
             "\t\t\tbool farmLead = helperUserId == \"DCF00001\";\n"
             "\t\t\tfor (const auto& member : req.party_deck_info)\n"
             "\t\t\t\tif (member.member_type == 0 && !farmLead)\n"
             "\t\t\t\t{\n"
             "\t\t\t\t\tconst auto rows = co_await transaction->execSqlCoro(\n"
             "\t\t\t\t\t\t\"SELECT unit_id FROM user_units WHERE user_id = $1 AND user_unit_id = $2;\",\n"
             "\t\t\t\t\t\tidentity.userId, static_cast<int64_t>(member.user_unit_id));\n"
             "\t\t\t\t\tfarmLead = !rows.empty() && leadingNumber(rows[0][\"unit_id\"].as<std::string>()) == 830118;\n"
             "\t\t\t\t}\n"
             "\t\t\tconst bool farmHelper = payClear && farmLead;\n"
             "\t\t\tconst auto rewardZel = (req.battle_result.zel + (payClear ? missionRecord->zel : 0))\n"
             "\t\t\t\t* (farmHelper ? 170 : 100) / 100;")
    s = once(s, "const auto rewardKarma = req.battle_result.karma + (payClear ? missionRecord->karma : 0);",
             "const auto rewardKarma = (req.battle_result.karma + (payClear ? missionRecord->karma : 0))\n"
             "\t\t\t\t* (farmHelper ? 170 : 100) / 100;")
    s = once(s, "static_cast<uint64_t>(baseExp) * static_cast<uint64_t>(100 + expBoostPercent) / 100);",
             "static_cast<uint64_t>(baseExp) * static_cast<uint64_t>(100 + expBoostPercent) / 100\n"
             "\t\t\t\t\t* (farmHelper ? 3 : 1));")
    s = "#include <random>\n" + s
    return once(s, "for (const auto& [itemId, qty] : parseItemDrops(req.battle_result.item_rewards))\n\t\t\t{\n",
                "for (auto [itemId, qty] : parseItemDrops(req.battle_result.item_rewards))\n\t\t\t{\n"
                "\t\t\t\tif (farmHelper) // CV131: +25%, the fraction paid by chance\n"
                "\t\t\t\t\tqty += (qty * 25 + std::random_device{}() % 100) / 100;\n")


def hit_drops(s):
    """Items a monster carried in chests drop from hits instead, as the client supports."""
    s = "#include <cmath>\n#include <format>\n#include <map>\n" + s
    s = once(s, "\tif (!MissionArchiver::populatePacket(*missionRecord, resp.mission_num)\n",
             r"""	// CV131: item drops on hits.  Which monsters carry which items is rolled here
	// and sent as certain drops, so the amount does not grow with the hit count.
	// Per clear this is 2.7 times what the chests paid; 4.3 times with the farm
	// friend or her as leader (with her +25% at quest end that makes twice as much).
	bool farmDrops = req.start_info.reinforce_user_id == "DCF00001";
	if (!farmDrops)
	{
		const auto identity = (co_await gme::getUserIdentity(theDb(), req.login_info)).nonEmpty();
		const auto leader = co_await theDb()->execSqlCoro(
			"SELECT u.unit_id FROM user_decks d"
			" JOIN user_units u ON u.user_id = d.user_id AND u.user_unit_id = d.user_unit_id"
			" WHERE d.user_id = $1 AND d.deck_type = 1 AND d.deck_num = $2 AND d.member_type = 0;",
			identity.userId, req.start_info.deck_num);
		farmDrops = !leader.empty() && leadingNumber(leader[0]["unit_id"].as<std::string>()) == 830118;
	}
	const double dropFactor = farmDrops ? 4.3 : 2.7;
	std::mt19937 dropRng{ std::random_device{}() };
	std::uniform_real_distribution<double> dropRoll(0.0, 1.0);
	auto served = *missionRecord;
	std::map<std::pair<uint32_t, uint32_t>, std::string> hitItems;
	for (size_t stageIdx = 0; stageIdx < served.stages.size(); ++stageIdx)
		for (size_t monsterIdx = 0; monsterIdx < served.stages[stageIdx].battle_monsters.size(); ++monsterIdx)
		{
			auto& monster = served.stages[stageIdx].battle_monsters[monsterIdx];
			double total = 0;
			std::map<std::string, std::pair<double, uint32_t>> items; // weight, amount per drop
			for (const auto& drop : monster.treasure_drops)
			{
				if (drop.weight == 0 || drop.amount == 0)
					continue;
				total += drop.weight;
				if (drop.target_type != 4 || drop.target_id.empty())
					continue;
				auto& item = items[drop.target_id];
				item.first += drop.weight;
				item.second = std::max(item.second, static_cast<uint32_t>(drop.amount));
			}
			if (items.empty() || monster.treasure_chest_chance == 0)
				continue;
			std::string encoded;
			for (const auto& [id, item] : items)
			{
				const double expected = monster.treasure_chest_chance / 100.0 * item.first / total * dropFactor;
				auto copies = static_cast<uint32_t>(expected);
				if (dropRoll(dropRng) < expected - copies)
					++copies;
				if (copies == 0)
					continue;
				if (!encoded.empty())
					encoded += ',';
				encoded += std::format("100.00:{}:{}", id, copies * item.second);
			}
			if (!encoded.empty())
				hitItems[{ static_cast<uint32_t>(stageIdx + 1), static_cast<uint32_t>(monsterIdx) }] = encoded;
			std::erase_if(monster.treasure_drops, [](const auto& drop) { return drop.target_type == 4; });
		}

	if (!MissionArchiver::populatePacket(served, resp.mission_num)
""")
    return once(s, "\t\tco_return HandleResult::error(\"Archive error\", \"Unable to populate mission start response\");\n\t}\n",
                "\t\tco_return HandleResult::error(\"Archive error\", \"Unable to populate mission start response\");\n\t}\n"
                "\tfor (auto& row : resp.battle_monster_groups)\n"
                "\t\tif (const auto found = hitItems.find({ row.battle_monster_group_id, row.group_order }); found != hitItems.end())\n"
                "\t\t\trow.item_drop = found->second;\n")


def rare_drops(s):
    """3% per clear for recipe materials that no quest drops (rare_drops.txt), from the boss."""
    text = pathlib.Path(__file__).with_name("rare_drops.txt").read_text()
    rows = [line.split() for line in text.splitlines()]
    table = "".join(f"\t\t{{ {int(m)}, {int(i)} }},\n" for i, m in rows)
    return once(s, "\tif (!MissionArchiver::populatePacket(served, resp.mission_num)\n",
                "\t// CV131: materials nothing else gives, 3% per clear, off the boss.\n"
                "\tstatic const std::multimap<uint32_t, uint32_t> rareDrops{\n" + table + "\t};\n"
                "\tif (!served.stages.empty())\n"
                "\t{\n"
                "\t\tsize_t boss = served.stages.size() - 1;\n"
                "\t\tfor (size_t i = 0; i < served.stages.size(); ++i)\n"
                "\t\t\tif (served.stages[i].is_boss)\n"
                "\t\t\t\tboss = i;\n"
                "\t\tconst auto range = rareDrops.equal_range(static_cast<uint32_t>(served.id));\n"
                "\t\tfor (auto it = range.first; it != range.second; ++it)\n"
                "\t\t\tif (dropRoll(dropRng) < 0.03)\n"
                "\t\t\t{\n"
                "\t\t\t\tauto& encoded = hitItems[{ static_cast<uint32_t>(boss + 1), 0u }];\n"
                "\t\t\t\tif (!encoded.empty())\n"
                "\t\t\t\t\tencoded += ',';\n"
                "\t\t\t\tencoded += std::format(\"100.00:{}:1\", it->second);\n"
                "\t\t\t}\n"
                "\t}\n\n"
                "\tif (!MissionArchiver::populatePacket(served, resp.mission_num)\n")


def drop_field(s):
    return once(s, 'doc "Encoded unit drop data for this monster."\n    }\n',
                'doc "Encoded unit drop data for this monster."\n    }\n\n'
                '    field item_drop type=str {\n        key "i30R8TAs"\n'
                '        doc "Items dropped by hits: chance:item_id:max, comma separated."\n    }\n')


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Unexpected server source near: {old[:70]!r}")
    return s.replace(old, new)


def gacha(s):
    if "// CV131:" in s:
        raise ValueError("Already patched")
    # Omni units (rarity 8) have no summon animation of their own; use the 7 star one.
    s = once(s, "\tif (effects.empty())\n\t{\n",
             "\tif (effects.empty() && rarity > 7)\n\t\treturn getGachaEffect(7);\n\n\tif (effects.empty())\n\t{\n")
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


# The summon pools come from the game's own files on the phone, so they are filtered at start.
STAR_POOLS = r'''	// CV131: two summon gates of our own: 99100 is 7 star and Omni only, 99101 is 4 to 6 star only.
	{
		std::vector<GachaPull> mid, top;
		// Fighters only: every fodder unit (frogs, crystals, totems, gods, mimics, golems) has no
		// Brave Burst. And only species the client's own unit table knows.
		std::set<int32_t> known;
		for (const auto& row : theServer()->cache().unitMst())
			known.insert(row.id);
		for (const auto& [id, unit] : UnitArchiver::instance().all())
		{
			if (!known.contains(static_cast<int32_t>(id)) || unit.bb_id.empty() || unit.bb_id == "0")
				continue;
			GachaPull pull{};
			pull.unit_id = id;
			pull.weight = 1;
			if (unit.rarity >= 4 && unit.rarity <= 6)
				mid.push_back(pull);
			else if (unit.rarity == 7 || unit.rarity == 8)
				top.push_back(pull);
		}
		auto base = std::find_if(records.begin(), records.end(),
			[](const GachaRecord& r) { return r.id == 2000; });
		if (base == records.end())
			base = std::find_if(records.begin(), records.end(),
				[](const GachaRecord& r) { return r.id != 1000; });
		if (base != records.end())
		{
			const GachaRecord model = *base;
			const auto add = [&records, &model](uint32_t id, const std::vector<GachaPull>& pool, const std::string& text) {
				if (pool.empty())
					return;
				GachaRecord record = model;
				record.id = id;
				record.pool = pool;
				record.caption_msg = "<center>[<color=255:255:0>" + text + " Summon</color>]<br>Only " + text + " units<center>";
				record.detail_msg = "<center>Only " + text + " units<center>";
				records.push_back(std::move(record));
			};
			add(99100, top, "7 Star and Omni");
			add(99101, mid, "4 to 6 Star");
		}
	}

'''


def archive(s):
    s = once(s, "\tcache_.clear();\n\tcache_.reserve(records.size());\n",
             STAR_POOLS + "\tcache_.clear();\n\tcache_.reserve(records.size());\n")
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
        "\t\t\t// CV131: the 7 star and Omni gate and the 4 to 6 star gate, priced like the Rare Summon.\n"
        "\t\t\tauto& rows = m_initrsp.gachas;\n"
        "\t\t\tauto& rail = m_gachaListRsp.gacha_categories;\n"
        "\t\t\tauto rare = std::find_if(rows.begin(), rows.end(), [](const auto& g) { return g.id == 2000; });\n"
        "\t\t\tif (rare == rows.end())\n"
        "\t\t\t\trare = std::find_if(rows.begin(), rows.end(), [](const auto& g) { return g.need_gems == 5; });\n"
        "\t\t\tif (rare != rows.end() && !rail.empty())\n"
        "\t\t\t{\n"
        "\t\t\t\tauto model = *rare;\n"
        "\t\t\t\t// Gate 2000 is type 20000, the tutorial door, which the client hides after the\n"
        "\t\t\t\t// tutorial. Ours take an ordinary rare gate's type and group.\n"
        "\t\t\t\tconst auto ordinary = std::find_if(rows.begin(), rows.end(), [](const auto& g) { return g.type == 2; });\n"
        "\t\t\t\tmodel.type = 2;\n"
        "\t\t\t\tif (ordinary != rows.end())\n"
        "\t\t\t\t\tmodel.gacha_group_id = ordinary->gacha_group_id;\n"
        "\t\t\t\tconst auto shown = rail.front();\n"
        "\t\t\t\tconst auto add = [&](int id, int order, const char* name, const char* image) {\n"
        "\t\t\t\t\tauto row = model;\n"
        "\t\t\t\t\trow.id = id;\n"
        "\t\t\t\t\trow.name = name;\n"
        "\t\t\t\t\trows.push_back(row);\n"
        "\t\t\t\t\tauto tile = shown;\n"
        "\t\t\t\t\ttile.id = 1310000 + order;\n"
        "\t\t\t\t\ttile.disp_order = order;\n"
        "\t\t\t\t\ttile.img = image;\n"
        "\t\t\t\t\ttile.gacha_id_list = std::to_string(id);\n"
        "\t\t\t\t\trail.push_back(tile);\n"
        "\t\t\t\t};\n"
        '\t\t\t\tadd(99100, 1, "7 Star and Omni Summon", "cv131_folder_v5_star7.png");\n'
        '\t\t\t\tadd(99101, 2, "4 to 6 Star Summon", "cv131_folder_v5_star4.png");\n'
        "\t\t\t}\n"
        "\t\t}\n"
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
			folder(131001, "Farming", "cv131_folder_v5_farming.png", 99999,
				{ kParadeGardenAreaId, 100001, areaOfMission(100000), areaOfMission(100310) });
			folder(131002, "Power-Up Paradise", "cv131_folder_v5_paradise.png", 9800,
				{ 101420, 102610, 102650, 102710 });
			folder(131003, "Collaborations", "cv131_folder_v5_collab.png", 9700,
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
    return once(s, old,
        '    LOG_INFO << "UpdateEventInfo: " << json;\n'
        '    std::string areas;\n'
        '    if (const auto error = glz::write_json(theServer()->cache().clientAreaMst(), areas); error)\n'
        '        co_return HandleResult::success("{}");\n'
        '    co_return HandleResult::success("{\\"3SG2wX0R\\":" + areas + "}");\n')


def pick_tiles(s):
    """Trim the finished rail. This also keeps out the selector gates, whose screen crashes."""
    start = s.index("co_await gme::addUnitPick(")
    anchor = "const auto& ec2 = glz::write_json(resp, buffer);"
    at = s.index(anchor, start)
    return s[:at] + NO_PICKER + s[at:]


NO_PICKER = r'''// CV131: the rail holds our two gates and one Honor Summon tile. Left as it is when ours are
	// not there (the tutorial's own rail).
	{
		const auto ours = [](const auto& tile) {
			return tile.gacha_id_list == "99100" || tile.gacha_id_list == "99101";
		};
		if (std::any_of(resp.gacha_categories.begin(), resp.gacha_categories.end(), ours))
		{
			bool honor = false;
			std::erase_if(resp.gacha_categories, [&](auto& tile) {
				if (ours(tile))
					return false;
				if (honor || tile.gacha_id_list != "1000")
					return true;
				honor = true;
				tile.disp_order = 3;
				return false;
			});
		}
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
    for name, edit in ((GACHA, gacha), (ARCHIVE, archive), (MISSION, lambda s: rare_drops(hit_drops(farm_buff(pin(parades(mission(s))))))), (CACHE, lambda s: sp_prices(speed(folders(banners(s))))), (EVENT, area_refresh), (KEYS, keys),
                       ("server/gimuserver/gme/handlers/ItemMix.cpp", craft_caps),
                       (USERINFO, pick_tiles), (GACHA, pick_tiles),
                       (FRIENDS, lambda s: helper_gear(friends(s))), (FRIENDS_H, friends_header), (FRIEND_GET, friend_get),
                       ("server/packet-generator/assets/net/mission.kdl", drop_field)):
        done[name] = edit(done[name] if name in done else (root / name).read_text())
    for name, text in done.items():  # written only once every edit has matched
        (root / name).write_text(text)
    print("PASS CV131 server: Honor Summon pool, 100 pulls, 450 Honor per run")


if __name__ == "__main__":
    apply(sys.argv[1])
