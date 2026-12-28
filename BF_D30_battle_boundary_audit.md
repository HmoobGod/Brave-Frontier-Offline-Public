# Brave Frontier Global D30 — ARM64 battle function boundaries
28 December 2026 | Read-only | D29 87116d5ed0670304a79abc103ac99f5795956b3c

D29 report matched GitHub and private Drive. Original APK and ARM64 library rehashed against D27. No game execution, patch, signing or installation. Only this analysis summary is shared.

## Dependency comparison
Ghidra 12.2 headless ELF import, no auto-analysis, 8 seconds per function, identical six D29 targets. Enabled library loading at depth one with the APK's ARM64 libc++_shared.so (SHA-256 ca8a1118abdd5316828fe895543062494b9c0225b8b861534447e708e16bbdde). Ghidra resolved 30 libgame.so externals, reducing 341 to 311. Six platform libraries were absent from this analysis project. The C++ library itself has another 131 unresolved references, counted separately. All six decompilations completed. All six pseudocode files matched D29 byte for byte, including warnings. The added dependency alone does not correct the observed call classification.

## Independent static check
Used ELF symbol sizes and LLVM 19 AArch64 decoding. For each immediate BL instruction in the four ranges, matched the PLT stub's GOT address to its JUMP_SLOT relocation, then cross-checked the result by PLT order. All 345 direct sites agreed. Counts describe static instructions, not execution frequencies or unique code paths.

| Function | Direct sites | Distinct direct names | Indirect BLR | BR |
|---|---:|---:|---:|---:|
| BattleManager::initialize | 88 | 30 | 5 | 0 |
| BattleManager::initBattle | 8 | 8 | 5 | 1 |
| BattleManager::update | 61 | 36 | 13 | 0 |
| TitleScene::initialize | 188 | 73 | 24 | 0 |

## D29 corrections
- The jump warning in the update output belongs to GameScene::pushSceneWithSceneID. Two calls misclassified as potential position-independent branches resolve to that scene routine and BattleItemList::update. Do not assume the discarded paths are unreachable.
- The initialize output includes a jump inside PlayerParty::changeNextTarget, outside the manager symbol.
- Only initBattle has a local register branch among the three manager functions. Its final instruction follows frame restoration and a table load, consistent with a virtual tail call. No specific runtime target or switch table established.
- Title initialization's flagged direct call resolves to GameLayer::clear. The 143 warning lines are not 143 verified defects.

## D31
Use bounded disassembly with PLT calls treated as calls, compare reachable blocks against D29, and separate confirmed indirect destinations from unknown dispatch. Prioritize update and initBattle. Do not infer runtime battle behavior, source completeness or offline readiness from this inventory.
