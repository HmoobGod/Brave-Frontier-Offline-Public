# Brave Frontier Global — D20 standalone native resource lookup harness

Date: 28 December 2026. Read-only continuation from D19 validator pass `8519fe88a5ec6bf9a0c45da1047c95d144d429c1`.

## Scope

Added `tools/native_resource_lookup_harness.py`. It is deliberately outside the APK and does not load or modify `libgame.so`. It models only the evidence-backed D9/D15 caller and basename boundary.

For an allowlisted resource, it checks the caller label, exact basename, exact byte size, and exact SHA-256. It returns `resolved_exact` only when all checks pass. Unknown basenames return `not_allowlisted`; absent files return `missing`; wrong callers return `caller_unmapped`; bad bytes return a mismatch status.

Example:

```text
python tools/native_resource_lookup_harness.py BF_D15_recovery_manifest.csv /path/to/pack --caller 'GameScene::updateFooter()' --name footer_btn2_home.png
```

## Evidence boundary

The D9 audit establishes direct native caller/resource references, including `ShopTopScene::initialize()`, `ShopTopScene::setLayoutControl()`, `ShopExtTopScene`, `ShopHelActionScene`, `ShopHelFightScene`, and `ShopItemBoxExtScene`. Exact archive path construction and edition selectors remain unresolved, so the harness intentionally uses exact basenames only and does not claim native path equivalence.

## Test disposition

- Syntax compiled successfully.
- The 16-file D19 pack remains the input fixture.
- The harness is fail-closed and read-only.
- No APK, native library, build, save, signer, package identity, or existing audit was changed.

## Next gate

Run positive footer/shop lookups and negative missing/hash/caller tests against the D19 pack. Then use bounded Ghidra call tracing to replace basename-only lookup with an evidenced native path/selector model.
