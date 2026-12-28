# D34 — read-only native reference lifecycle and suspend/resume audit

Date: 2026-12-28. Parent: 39ef9a64d634349e7faaa569622cd52db91b19ed.

## Provenance
- D33 report was recovered from the exact GitHub commit and matched the Drive copy (file 1YEz2xhuJzT3IIDl8NZi7GrAVjuNrEheM; SHA-256 60c1ec3600c57a77150bf16803c194b66b40a3a7ce6472c25c03408ce9783677).
- ARM64 library SHA-256: 076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95.
- Both authoritative Drive project documents were consulted. Neither contained the D33 checkpoint; the owner-pinned commit and matching report control this audit.

## Static diagnostic results

An aligned ARM64 direct-branch inventory, including recognized ELF linkage stubs, covering the previously established executable section, found 34 sites across eight named targets. All 34 were attributable to named enclosing routines. No indirect-call completeness is claimed.

| Diagnostic target | Direct sites |
|---|---:|
| Current manager reference setter | 2 |
| Evacuation reference setter | 2 |
| State reset | 2 |
| Suspend data load | 1 |
| Suspend data creation | 2 |
| Suspend data encoding | 7 |
| Suspend data parsing | 3 |
| Manager resume | 15 |

The ordinary registration and invalidation sites belong to construction and destruction respectively. This supports explicit invalidation at destruction, but does not establish the absence of stale aliases or balanced reference lifetimes. The evacuation reference belongs to a separate arena-related path in the direct-call inventory. Reset includes two reference-release call sites; execution conditions and dynamic ownership balance remain unverified.

Suspend data handling is distinguishable from ordinary in-memory resume. The latter has presentation/audio subsystem dependencies. Suspend data creation is also referenced by a request-building routine, so local serialization evidence alone does not establish complete offline functionality or a validated persistence format. No request payloads or endpoint behavior were reconstructed.

D33's narrower 14 scene-related resume references are not the complete direct-call total: the expanded D34 scope identifies 15, including a non-scene caller. This is a scope clarification, not evidence of a runtime change.

## Acceptance status
- Static direct-call inventory: PASS within stated bounds.
- Explicit registration/invalidation observations: supported.
- Dynamic reference counts, indirect dispatch, Android background/foreground lifecycle, save durability, process-death restoration, and actual offline acceptance: NOT TESTED.
- No new Ghidra decompilation, executable edits, builds, signing, installation, game asset copying, or source reconstruction. Existing inputs were used read-only.

## Next diagnostic gate
Validate ownership and lifecycle boundaries using authorized runtime observations where available; distinguish ordinary pause/resume from process-death restoration. Record unknowns rather than infer a working implementation. Preserve every prior build, asset, save and signer. Archive this report separately without modifying the development master.
