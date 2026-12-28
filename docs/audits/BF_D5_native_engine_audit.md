# Brave Frontier Global — D5 footer jump-table and shop archive recovery

Date: 28 December 2026. Read-only continuation of D4. The recovered ARM64 library remains SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95` inside APK SHA-256 `346d29478b3a2a8246c79267abf7c5d9e1e785b10d63677dbdf93fb14d139bf9`.

## Correct jump-table location

`GameScene::updateFooter()` loads the footer type from the global slot at `0x287ee70`, bounds it to values below 8, then indexes a 16-bit relative-offset table at raw ELF address `0x2348fa0`. The table base for dispatch is raw `0x15febc4`.

| Footer type | Table entry | Target block | Result |
|---:|---:|---:|---|
| 0 | `0x0000` | `0x15febc4` | Entry/default block at the function's dispatch region |
| 1 | `0x041a` | `0x15ffc2c` | Common fallback/update path |
| 2 | `0x0171` | `0x15ff188` | Dedicated update block |
| 3 | `0x041a` | `0x15ffc2c` | Common fallback/update path |
| 4 | `0x041a` | `0x15ffc2c` | Common fallback/update path |
| 5 | `0x0030` | `0x15fec84` | Dedicated block containing the type-42 (`0x2a`) check |
| 6 | `0x041a` | `0x15ffc2c` | Common fallback/update path |
| 7 | `0x0260` | `0x15ff544` | Dedicated block with additional state and control handling |

This corrects the D4 table-location uncertainty. The earlier address used for the table was in the wrong rodata page. The corrected table is supported by the actual ARM64 sequence at `0x15feb90`–`0x15febac`, which loads the table, scales the 16-bit entry by four and adds it to `0x15febc4`.

## Bounded block findings

- The type-2 block reaches the existing type-42 comparison at `0x15fed54`. It performs the separate provider/state checks documented in D4.
- The type-7 block begins at `0x15ff544`, iterates through controls, checks a result against `3`, then branches into additional footer/control handling. It reaches the type-99 (`0x63`) normalization blocks later in the same function.
- The common path at `0x15ffc2c` contains repeated type-99 comparisons. One block conditionally clamps the active value to `0x63` before updating two controls and formatting the value into a UI object.
- The type-41 (`0x29`) comparison remains in the block at `0x15ff188`, after the type-2-specific region. It is gated by a global feature byte and a provider selector `9` before an indirect callback.
- Types 101, 102 and 103 remain direct `setFooter` dispatch values for the three Challenge Arena layout resources. They are outside the below-8 jump table.

## Shop archive inspection

Drive still exposes these three private folders named `shop_top`:

`1C7CPza7QNU87gM-uGLq-FyFIV55iLhCC`, `1_GKIDRLkgmbgBToMLggsD5d5xK42kj6R`, and `1ooYXA1RXCHj8SQpRVKce3Q7SQjBdb3iM`.

Direct folder fetches and parent-filter searches returned zero child entries for all three. A file-level search also returned no standalone `layout_shop_topV2.csv`. Therefore these remain inaccessible archive leads. No asset was copied, substituted or marked recovered.

## Tool and preservation status

Ghidra 12.2 with JDK 25 was restored after workspace cleanup. A fresh AArch64 import completed. Bounded decompilation completed for `updateFooter`, `resetFooter`, and `ShopTopScene::initialize`. The full `setFooter` method still times out. No APK, build, save, main branch file, signer, package identity or safeguard was changed.

## Next target

Resolve the dedicated type-2 and type-7 blocks into named native callees using the symbol table and bounded call graph, then inspect whether the three Drive folders can be materialized through a different file-level connector route.

