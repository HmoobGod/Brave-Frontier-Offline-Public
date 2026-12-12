# CV88 original enhancement and reward routing

Parent: 099687c39569a4654061f9ed36dba72ea18498ac.
The private V26 client getter audit confirmed the exact FeSkillGet URL leaf
and empty UnitOmniEvo URL. The four reward route IDs and leaves match the
native getters and public registry. Compiled ARM64 server exports all six
handlers. The pinned community server source implements the relevant
account-scoped reward and enhancement operations. Reuse it under its
AGPL-3.0 terms; no upstream handler implementation is copied.
The adapter accepts only original matching local requests and replies;
does not construct claims, infer rewards, replay or change save logic.
No changes to original client binaries, resources, or CV86 recovery.
Actual native URL composition for empty getters, game screens, transactions,
and original gameplay still require authorized private ARM64 validation.
Generate with `python3 tools/native_conversion/cv88/prepare.py OUTPUT`.
