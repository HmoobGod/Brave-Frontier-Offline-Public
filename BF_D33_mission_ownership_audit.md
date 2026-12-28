# Brave Frontier Global D33 — Native ownership and resume audit
December 28, 2026 | Read-only | D32 6d838c11692abe976637ab5f3af82998223544eb

Verified D32 against the exact GitHub commit and private Drive checksum. Rehashed the existing ARM64 library against D27. Used LLVM 19 instruction decoding and ELF symbol/relocation records. No binary modification, execution, save changes or signing.

## Mission manager references
A direct immediate-field store scan across 1,227 distinct named function ranges (192 MissionScene ranges, 1,035 BattleManager-family ranges) confirms the scene constructor clears the manager reference and initialize assigns it. No further direct stores to that field were observed within the named scope. Computed-address stores, aliasing, external functions and unnamed code are outside this negative result.

The base BattleManager constructor calls the shared BattleState accessor and sets its manager reference. BattleUnit construction and initPartsDeadSet retrieve that shared manager reference. The BattleState manager setter and getter are leaf routines with no calls; no reference-count ownership inferred from them. An evacuation setter also exists and has not been validated for lifetime transitions. The mission destructor contains conditional reference releases, including a guild-raid condition. Balanced ownership and absence of stale references remain unproven.

## Resume evidence
Named call inventory separates MissionScene::initBattle reaching loadSuspendData from ordinary resume calls in mission event/script and pause-scene handlers. The suspend writer, reader and parser are distinct native routines. Both writer and reader directly reference party accessors. Reader references include UI refresh and retain/release calls, whose receiver types are not all established. No save schema or round-trip behavior recovered from call names.

## Remaining party references
An immediate-offset store scan across the executable text yielded 101 candidate sites after excluding stack stores (26 lacked a containing named range in this index). This deliberately overinclusive scan cannot prove receiver type. Four previously unaccounted nonzero stores were located in BattleUnit::exitTurn. Receiver provenance links them to the manager reference obtained from BattleState; their values are returned by virtual dispatch. Ten unit primary virtual tables (including the abstract base) contain matching type-info and role evidence: nine concrete table candidates name getMyParty implementations, while the base slot is pure virtual. The two candidate references are therefore supported as party references rather than unidentified arbitrary values. Specific live types, lifetime, and overridden defeat checks remain open. The other direct named manager stores in the bounded scan clear the references.

## Validation and limitations
Static source/caller attribution only, without claiming concrete runtime dispatch, ownership balance, save compatibility, or playable offline gameplay. No proprietary code, layout or asset reproduced in this report. D32 and older checkpoints remain intact.

## D34
Reconcile static ownership evidence using a bounded reference lifecycle inventory, prioritize the remaining uncertainty around suspend/resume and shared reference invalidation. Document limitations and compare archival or authorized runtime evidence if available. Do not modify the APK or reconstruct game implementation.
