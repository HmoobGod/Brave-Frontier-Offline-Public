# D35: review of D29-D34 reference ownership evidence

Date: 2026-12-28. Parent: e8413db796d84fae77672e060b160da28b174c62.

## Scope
Document review only. The ARM64 library was NOT opened or rehashed: the private Drive copy exceeds the connector's 10 MB download limit. No new static or runtime findings about the binary are claimed.

## Checked
- D34 report: the GitHub blob at e8413db and the private Drive copy are identical (3,125 bytes, SHA-256 b03276edbc76577dbe3aff04149b46c17f1c2b87038304fc1689e941acf2be44).
- D34 table rows sum to the stated 34 across eight targets.
- D32 receiver recount is internally consistent: 7+2+4 = 13 update sites, 2+3 = 5 initBattle sites.

## Limits of the D34 evidence
1. Not reproducible from the report: it gives no site addresses, exact symbol names or script. The counts are recorded, not independently verified.
2. Direct-branch inventory only. Virtual calls and function-pointer calls are outside it, so it cannot show that a routine has no other callers.
3. The report does not say whether tail branches (B) were counted along with BL.
4. Registration at construction and invalidation at destruction does not establish safe lifetime. D33 found no retain/release in the manager setter or getter, so the shared reference should be treated as possibly non-owning.
5. D33's store scan covers immediate-offset stores in named ranges; 26 of 101 candidate sites had no named range.

## Hypotheses to test (not findings)
- H1: if a second manager is constructed before the first is destroyed, an unconditional clear in the first destructor would erase the newer registration.
- H2: the party references stored by BattleUnit::exitTurn may outlive the parties if no teardown path clears them.
- H3: the evacuation reference (arena path) may not be cleared on every exit.
- H4: after process death, ordinary resume cannot apply (in-memory objects are gone); restoration would depend on suspend data having been written durably beforehand.

## Next static checks (need the library)
- Export each of the 34 sites as address, enclosing symbol, target and branch type.
- Read both manager destructors' and constructors' setter arguments and guarding conditions (H1).
- List every read and clear of the references in H2 and H3.
- Trace who triggers suspend data creation, to see whether backgrounding reaches it.

## Runtime evidence needed (owner device, authorized build, test save copy)
Record for each case: build hash, steps, timestamps, filtered log, and before/after hashes of app-private save files where accessible.
1. Background and foreground mid-battle, short and long.
2. Process kill mid-battle, then relaunch: is restoration offered, and which turn, HP, gauges and waves return?
3. Kill during a turn animation and between waves.
4. Two consecutive battles, and an arena battle followed by a quest (H1-H3).
5. Airplane mode for case 2, since suspend creation is also referenced by a request-building routine.
A release build may not permit app-private file access or a debugger; screen recording and logcat are the minimum.

## Status
Independent verification of D34 counts: BLOCKED (library access). Runtime behaviour: NOT TESTED. No binaries, builds, signing, installation, assets or saves touched.

## Recommended D36
With the library available: the address-level export and the H1 check.
