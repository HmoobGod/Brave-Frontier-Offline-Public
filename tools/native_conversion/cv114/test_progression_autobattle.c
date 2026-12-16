#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "cv114_policy.h"
#include "init_route.h"
#include "reward_route.h"
#include "tutorial_route.h"
#include "startup_get.h"

static unsigned checks;
#define OK(x) do { ++checks; if (!(x)) { fprintf(stderr, "FAIL line %d\n", __LINE__); return 1; } } while (0)

static const char *canonical = "https://bf-offline.invalid/bf/gme/action.php";

static void envelope(char *out, size_t n, const char *id, int reply) {
    snprintf(out, n,
             "{\"F4q6i9xe\":{\"Hhgi79M1\":\"%s\",\"aV6cLn3v\":\"%s\"},"
             "\"a3vSYuq2\":{\"Kn51uR4Y\":\"AAAAAAAAAAAAAAAAAAAAAA==\"}}",
             id, reply ? "---" : "1");
}

int main(void) {
    /* 1. Verify all 9 CV114 progression & material acquisition routes */
    const int kinds[] = {
        CV114_SHOP_USE,
        CV114_SLOT_ACTION,
        CV114_JOURNAL_INFO,
        CV114_JOURNAL_TASK,
        CV114_JOURNAL_MILESTONE,
        CV114_GIFT_INFO,
        CV114_GIFT_FIX,
        CV114_SUMMONER_MIX,
        CV114_SUMMONER_SKILL,
    };
    const char *ids[] = {
        "xe8tiSf4", "vChFp73J", "32Gwida0", "2y48D13d", "3a83iY3r",
        "ifYoPJ46", "gLRIn74v", "nv4d3O7F", "qWkYyw5i",
    };
    const char *leaf[] = {
        "T10fSAQ6", "IX2Mx90h", "", "", "",
        "sgeM70Nz", "L0Q3rMBW", "95qK947w", "449Pf7Dx",
    };
    char req[512], resp[512], url[256];

    for (int i = 0; i < 9; i++) {
        int k = kinds[i];
        envelope(req, sizeof(req), ids[i], 0);
        envelope(resp, sizeof(resp), ids[i], 1);

        OK(cv57_game(k));
        OK(cv57_game_kind(canonical, strlen(canonical), req, strlen(req)) == k);

        snprintf(url, sizeof(url), "https://bf-offline.invalid/actionSymbol/%s.php", leaf[i]);
        OK(cv57_game_kind(url, strlen(url), req, strlen(req)) == (*leaf[i] ? k : 0));

        snprintf(url, sizeof(url), "http://bf-offline.invalid/bf/gme/actionSymbol/%s.php", leaf[i]);
        OK(cv57_game_kind(url, strlen(url), req, strlen(req)) == (*leaf[i] ? k : 0));

        const char *foreign = "https://example.org/bf/gme/action.php";
        OK(!cv57_game_kind(foreign, strlen(foreign), req, strlen(req)));

        snprintf(url, sizeof(url), "%s?x=1", canonical);
        OK(!cv57_game_kind(url, strlen(url), req, strlen(req)));

        bf_response_v1 r = {200, {resp, strlen(resp)}, 0, 0};
        OK(cv79_reply(k, &r) == CV79_OK);
        OK(cv108_response_cap(k) == CV54_RESP_CAP);
        OK(!cv79_reply(kinds[(i + 1) % 9], &r));

        /* Never admitted before account ready or mid-battle */
        OK(!cv78_next(CV54_INIT, k, 0, 0, 0));
        OK(!cv78_next(CV68_MISSION_START, k, 1, 1, 1));
        OK(cv78_next(k, CV67_HOME, 1, 1, 1));
        OK(cv78_next(k, CV68_MISSION_START, 1, 1, 1));
        OK(!cv79_next(CV67_HOME, k, CV79_CLOSE, 1, 1, 1, CV67_HOME));
    }

    /* Menu-safe routes allowed from Home */
    OK(cv78_next(CV67_HOME, CV114_SHOP_USE, 1, 1, 1));
    OK(cv78_next(CV67_HOME, CV114_SLOT_ACTION, 1, 1, 1));
    OK(cv78_next(CV67_HOME, CV114_JOURNAL_INFO, 1, 1, 1));
    OK(cv78_next(CV67_HOME, CV114_GIFT_INFO, 1, 1, 1));
    OK(cv78_next(CV67_HOME, CV114_SUMMONER_MIX, 1, 1, 1));
    OK(cv78_next(CV67_HOME, CV114_SUMMONER_SKILL, 1, 1, 1));

    /* Reward/gift claim routes strictly require their exact info predecessor */
    OK(!cv78_next(CV67_HOME, CV114_JOURNAL_TASK, 1, 1, 1));
    OK(!cv78_next(CV67_HOME, CV114_JOURNAL_MILESTONE, 1, 1, 1));
    OK(!cv78_next(CV67_HOME, CV114_GIFT_FIX, 1, 1, 1));
    OK(cv78_next(CV114_JOURNAL_INFO, CV114_JOURNAL_TASK, 1, 1, 1));
    OK(cv78_next(CV114_JOURNAL_INFO, CV114_JOURNAL_MILESTONE, 1, 1, 1));
    OK(cv78_next(CV114_JOURNAL_TASK, CV114_JOURNAL_MILESTONE, 1, 1, 1));
    OK(cv78_next(CV114_GIFT_INFO, CV114_GIFT_FIX, 1, 1, 1));
    OK(cv78_next(CV114_GIFT_FIX, CV114_GIFT_FIX, 1, 1, 1));
    OK(!cv78_next(CV114_JOURNAL_INFO, CV114_GIFT_FIX, 1, 1, 1));
    OK(!cv78_next(CV114_GIFT_INFO, CV114_JOURNAL_TASK, 1, 1, 1));

    /* 2. Verify CV114 Auto Battle auto-start policy truth table */
    uintptr_t valid_pc = 0x10783b4u;
    OK(cv114_autobattle_site(valid_pc));
    OK(!cv114_autobattle_site(valid_pc - 4u));
    OK(!cv114_autobattle_site(valid_pc + 4u));
    OK(!cv114_autobattle_site(0u));
    OK(!cv114_autobattle_site(0x17f35a4u)); /* story site must never match battle site */

    /* Positive case: all guards satisfied */
    OK(cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 0, 1, 1, 1, 0, 0));

    /* Negative cases: each single guard failure must fail closed */
    OK(!cv114_autobattle_allowed(0, 1, 1, 0, valid_pc, 0, 1, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 0, 1, 0, valid_pc, 0, 1, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 0, 0, valid_pc, 0, 1, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 1, valid_pc, 0, 1, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, 0u,       0, 1, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 1, 1, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 0, 0, 1, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 0, 1, 0, 1, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 0, 1, 1, 0, 0, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 0, 1, 1, 1, 1, 0));
    OK(!cv114_autobattle_allowed(1, 1, 1, 0, valid_pc, 0, 1, 1, 1, 0, 1));

    printf("PASS CV114 progression routes (9) and Auto Battle auto-start policy checks=%u\n", checks);
    return 0;
}
