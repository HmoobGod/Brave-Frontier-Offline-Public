# D36: call-site reproduction and manager reference lifetime

Date: 2026-12-28. Parent: 0202781a014cd59ceb04f6eb75c5890e769e5d15. Read-only static analysis (llvm-objdump, readelf).

## Input does not match the audited library
- Analysed file SHA-256: 17b833e2519856a3a6d017c8f246b29db5147ae78b971716090fd78563e94266
- D1-D34 recorded SHA-256: 076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95
- Same: size 42,564,848 bytes (as D27); FUNC rows 75,198 / 68,882 distinct; BattleManager 128/127, MissionScene 194/192, BattleUnit 953/952 (as D29).
- Build ID: d0c5b70a6833160c9ac3a346be68adbcfc4c8d06.
- The cause and location of the difference are unknown. Findings below apply to the analysed file only.

## D34 call sites
All eight counts reproduce (2, 2, 2, 1, 2, 7, 3, 15 = 34). The total includes unconditional tail branches as well as BL. Direct branches only.

## Manager reference lifetime (static)
1. The current-manager setter is a single pointer store. No retain or release: the setter takes no reference.
2. The BattleManager destructor passes null to that setter unconditionally, without checking that the stored manager is itself. H1's mechanism is confirmed. Whether two managers ever overlap is not established.
3. The evacuation setter copies a non-null current pointer to a second slot without retaining it. The BattleManager destructor does not clear that slot (H3 mechanism).
4. resetBattleState releases both slots (once if they are equal) and clears them, although neither setter retains. Which reference it is releasing depends on the creating code, not yet traced.
5. The evacuation setter's direct callers are the two arena exitArena routines. Both direct reset calls are in ColosseumResultFriendRequestScene's destructor.

No crash, double release or stale access has been demonstrated.

## Next
Obtain the file matching 076c8ed1 (from the D1 APK) or explain the difference. Then trace scene creation and release order for overlap, and readers of the evacuation slot.
