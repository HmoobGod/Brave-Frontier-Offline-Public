# Brave Frontier Global D31 — Battle manager control flow
December 28, 2026 | Read-only | D30 66d5366606fa08c87e90daff1e1b1c645a8e19e8

D30 GitHub content and private Drive SHA-256 matched the local report. ARM64 library SHA-256 076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95 rechecked. Static analysis only. No original code, game data or executable included.

## D29 warning reconciliation
LLVM 19 AArch64 decoding, bounded by ELF symbol sizes. Traverse both conditional successors, follow in-range unconditional branches, stop at returns, terminal register branches and external tail transfers. Model BL and BLR with normal return edges. Compare the D29 discarded block starts after removing Ghidra's image bias. This is potential reachability, not evidence of execution.

- BattleManager::update: 262/262 instructions structurally reachable, including all 19 discarded starts and 13 indirect calls. Treating both D29 suspect calls as terminating leaves 189 instructions, 0/19 discarded starts and 8 indirect calls.
- Control experiment: suppressing only the return edge at GameScene::pushSceneWithSceneID leaves all 262 reachable. Suppressing only the return edge at BattleItemList::update reproduces the entire 73-instruction difference. This explains the observed warning pattern without proving that the callee always returns.
- BattleManager::initBattle: 61/61 instructions structurally reachable, five indirect calls plus one final register transfer.

## Dispatch evidence
Checked receiver register provenance and primary virtual table relocations against matching type-info headers for the base manager and nine named subclasses. Six distinct manager slots account for 9/13 update calls and 2/5 initBattle calls plus the final transfer. The roles are arena, colosseum and sandbag checks, enemy status update, mode-specific update and mode-specific initialization. The eight other calls use separate objects, so manager tables do not establish their destinations.

The final transfer in initBattle is consistent with virtual dispatch to initBattleChild, not evidence of a local switch. The base slot is pure virtual. The mission table points to MissionBattleManager::initBattleChild and its update counterpart points to MissionBattleManager::updateChild. Colosseum instead shares Arena implementations for both slots. These are conditional targets. No live receiver was observed.

## Next
D32: verify which scene creates and selects the mission manager and whether its lifetime reaches these two dispatch sites. Check the normal return path of BattleItemList::update. Keep static alternatives separate from device observations. No full battle recovery or offline gameplay claim.
