# Brave Frontier Global — D25 verified-library remount and ShopTop path-helper status

Date: 28 December 2026. Read-only continuation from D24 commit `306c34fb8a206e4aa6dfe9e9bb95ff78f633ac11`.

## Remount result

The new execution environment started successfully, but the verified `/tmp/bfglobal.so` and prior `/tmp/d22_ghidra` outputs were not present. A Drive search for `libgame.so` and Brave Frontier APK material did not locate a raw native-library file suitable for remounting; it returned unrelated documents and project status files.

Because the verified binary bytes were unavailable, no fresh Ghidra trace was run and no new path-helper or selector claim is made.

## Preserved D24 evidence

- `btn_base` is the only directly recovered ShopTop control identifier.
- Length buckets `0xc`, `0x10`, and `0xd` remain unnamed.
- The native path chain remains caller → resource literal → path helper → archive lookup → edition fallback.
- Final archive path and edition selector remain unresolved.

## Required input to continue D25 tracing

Remount the exact ARM64 library with SHA-256:

`076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`

Once available, run only `ShopTopScene::setLayoutControl()` and its direct call targets with `-noanalysis`; do not substitute a different edition or APK.

## Safety disposition

No APK, native library, build, save, signer, package identity, or existing audit was changed. This is an evidence-preserving blocker, not a path-resolution result.
