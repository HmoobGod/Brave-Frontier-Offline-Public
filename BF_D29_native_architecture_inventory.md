# Brave Frontier Global D29 — ARM64 inventory and decompiler quality
2026-12-28 | Read-only | D28 base 2a97da9ee5c6fe532b82c92b55be0c759a4d8f28

Recovered the D28 report from the existing workspace and matched its SHA-256 against private Drive metadata. Re-downloaded the D1 archive and hashed the APK and extracted arm64-v8a/libgame.so. Both match D27. No APK execution, patch, signing, install or game asset changes.

## Coverage baseline
readelf -W --dyn-syms, defined FUNC entries only: 75,198 rows, 68,882 distinct symbol values. Includes middleware and aliases, excludes unnamed internal functions. These counts cannot support a percentage of game logic recovered. D22 had six completed outputs from eight UI targets. D29 adds six distinct non-UI-only targets. The combined sample is not a census of prior research.

Exact demangled prefixes, rows / distinct values within each prefix:
- AppDelegate 9/7, TitleScene 36/34, GameScene 498/497
- MissionScene 194/192, MissionBattleManager 289/285
- BattleManager 128/127, BattleParty 207/206, BattleState 112/110, BattleUnit 953/952
- SaveData 213/212, UserState 287/285, DataMstManager 300/298
- ShopTopScene 18/16, cocos2d 5717/5387

## Fresh Ghidra 12.2 headless run
AArch64 ELF import with -noanalysis and eight seconds per target. All six returned pseudocode. WARNING lines counted from each output, not a score of correctness.

| Target | Warning lines | Interpretation |
|---|---:|---|
| AppDelegate::applicationDidFinishLaunching | 1 | Overlapping globals |
| TitleScene::initialize | 143 | Suspect call classification and discarded blocks |
| GameScene::update | 0 | Cleanest output, still needs validation |
| BattleManager::initialize | 4 | Indirect jump unresolved |
| BattleManager::initBattle | 2 | Indirect jump unresolved |
| BattleManager::update | 27 | Call classification and indirect jump unresolved |

No external libraries configured. Ghidra reported 341 unresolved symbols. The APK bundles libc++_shared.so. A separate ELF name comparison matched 39 of 352 unique undefined dynamic names against that dependency after dropping version suffixes. The two tools count different populations. Name overlap does not prove binding or explain all warnings.

## D30 priority
Check function boundaries and indirect calls against the ARM64 instructions, starting with BattleManager::initBattle and update. Compare to a dependency-aware import and record which warnings actually change. Keep title dispatch tentative. No runtime behavior, full battle logic, or offline play established. No native code or assets included in this report.
