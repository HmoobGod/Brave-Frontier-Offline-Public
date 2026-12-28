# Brave Frontier Global D32 — Mission battle lifecycle
December 28, 2026 | Read-only ARM64 analysis | D31 c71bd67cf32013c1b29c36870f9b896f8283bd2d

Matched the D31 report to GitHub and private Drive and rehashed the D29 extraction against the D27 ARM64 digest. Used LLVM 19 instruction decoding, named ELF symbol ranges, PLT relocations, receiver register tracking and primary virtual tables. No execution, asset changes, signing or installation.

## Mission manager
MissionScene::initialize contains allocation and MissionBattleManager construction, then stores that object in a scene field. It later reloads that field for BattleManager::initialize with the scene as an argument. MissionScene::initBattle has two manager initialization call sites through that same field. MissionScene::loopBattle reloads it for BattleManager::update. Additional event and party-change callers exist. The scene destructor reads the same field for cleanup and reference release. This supports D31's mission-specific child targets on the constructed path. It does not establish a single manager across every mode or prove no intervening reassignment. A conditional guild raid release warrants an ownership check before drawing conclusions about lifetime.

## Correction to D31
Recounting by receiver gives 7 manager calls among 13 update BLR sites, not 9. The 5 initBattle BLR sites comprise 2 manager and 3 party calls. The final BR is a separate manager tail transfer. Thus 9 non-manager BLR sites need accounting, not 8. Prior report preserved.

| Receiver and candidate role | Update | InitBattle |
|---|---:|---:|
| Manager virtual calls | 7 | 2 |
| Scene push | 2 | 0 |
| Party defeat check | 4 | 0 |
| Party initialization | 0 | 3 |

Both scene calls match GameScene::pushScene in the game and mission tables. Player, enemy and field getters identify the three party fields. PlayerParty overrides initialization while the sampled enemy and field tables use BattleParty::initBattle. Two defeat checks use known player/enemy fields. Two additional receivers are inferred from BattleParty::getAliveCnt on each and a matching virtual slot. Their concrete types remain open. Two minigame monster tables override the defeat method, so a single universal target would be incorrect.

## D30–31 return question
BattleItemList::update has a count-zero branch directly to register restoration and RET before any nested call. This disproves a universal no-return interpretation. Keep the normal return edge and the 73 further potentially reachable instructions in the static model. No runtime path frequency or gameplay outcome inferred.

## D33
Check scene ownership and changes of the manager field, especially resume and guild raid paths. Locate writes to the two additional party references and distinguish base versus overridden defeat checks. No claim of working offline gameplay.
