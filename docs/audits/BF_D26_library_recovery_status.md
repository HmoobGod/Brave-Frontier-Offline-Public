# Brave Frontier Global — D26 verified libgame.so recovery status

Date: 28 December 2026. Read-only continuation from D25 commit `29b131c24c8758677e91e21496de0ec11ec8f765`.

## Recovery result

Drive searches for the exact SHA-256, `libgame.so`, `bfglobal.so`, and Android APK MIME type did not locate the verified raw library or APK. The results were audit documents and unrelated files only. No substitute binary was downloaded or analyzed.

Required library SHA-256:

`076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`

## Tracing status

No new Ghidra run was performed because the input bytes were unavailable. D22/D23 remain the latest verified native evidence:

- `btn_base` is confirmed.
- Selector buckets `0xc`, `0x10`, and `0xd` remain unnamed.
- Final ShopTop path helper and edition selector remain unresolved.

## Safe recovery requirement

To resume D25-style tracing, restore the exact verified library bytes to the workspace or provide a Drive/GitHub file containing that exact SHA-256. Any different APK or library must be treated as a new edition and rejected from this audit.

No APK, native library, build, save, signer, package identity, or existing audit was changed.
