# Brave Frontier Global — D24 ShopTop selector and path-helper status

Date: 28 December 2026. Read-only continuation from D23 commit `9a350d9024a93789f3b979c123108b3082a8b99b`.

## Recovery check

The execution environment restarted after D23, so the temporary APK and Ghidra decompiler outputs are not present locally. D22/D23 saved reports remain the source of truth for the verified `btn_base` comparison and selector-length branches. No new decompiler output is claimed in this checkpoint.

## Bounded selector map

| Evidence | Current interpretation | Status |
|---|---|---|
| `btn_base` literal comparison | ShopTop base-control dispatch | Confirmed by D22 decompiler |
| length `0x8` bucket | Contains `btn_base` branch | Confirmed |
| length `0xc` bucket | Additional ShopTop control family | Name unresolved |
| length `0x10` bucket | Additional ShopTop control family | Name unresolved |
| length `0xd` bucket | Additional ShopTop control family | Name unresolved |

The buckets are layout-control dispatch conditions, not edition selectors. They must not be renamed to `gem`, `unit`, `item`, `friend`, `buy_item`, or `stamp` without direct literal evidence.

## Path-helper boundary

The native resource path is modeled as:

`scene caller → layout-control/resource literal → path-building helper → archive/runtime lookup → edition/theme fallback`

Current evidence proves the scene caller and at least one resource/control literal. It does not identify the helper function, final archive directory, or edition/theme fallback branch. Therefore the external-pack harness remains basename/hash based and fail-closed.

## Next bounded action

When the verified library is remounted, perform a fresh `-noanalysis` Ghidra import targeting only `ShopTopScene::setLayoutControl()` and its direct call targets. Capture only string-producing calls and conditional selector branches. Do not run whole-library analysis and do not infer missing control names from branch lengths.

No APK, native library, build, save, signer, package identity, or existing audit was changed.
