# Brave Frontier Global — D4 native call-block recovery

Date: 28 December 2026. Read-only continuation of D3. The recovered APK SHA-256 is `346d29478b3a2a8246c79267abf7c5d9e1e785b10d63677dbdf93fb14d139bf9`; embedded ARM64 `libgame.so` SHA-256 is `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Ghidra recovery

The pruned workspace was restored from the private Drive APK. Ghidra 12.2 and JDK 25 were reinstalled. A fresh AArch64 ELF import completed successfully. Bounded decompilation completed for `GameScene::updateFooter`, `GameScene::resetFooter`, and `ShopTopScene::initialize`. The full `GameScene::setFooter` method still times out, so its smaller ARM64 call windows were analyzed directly.

## Recovered caller blocks

| Native constant | Caller block and evidence | Safe interpretation |
| --- | --- | --- |
| 41 (`0x29`) | `updateFooter` compares `plVar8 + 0x244` to `0x29`, checks a global feature byte, calls a provider with selector `9`, invokes an indirect method, then emits selector `0x41` before a follow-up state check. | A gated special update path. The binary does not identify its user-facing mode name. |
| 42 (`0x2a`) | `updateFooter` compares the same state field to `0x2a`, checks a second provider result, then builds and displays a separate footer-related object. | A second gated special update path. It is distinct from type 41. |
| 99 (`0x63`) | Multiple blocks in `updateFooter` normalize or compare the active value to `0x63`. One block uses a conditional select to clamp values above the supported range to `0x63`, then updates two controls and formats the active value into a UI object. | 99 is a fallback/sentinel-like footer state used repeatedly in update logic. The exact label is unproven. |
| 101 (`0x65`) | `setFooter` compares `w8` to `0x65` and reaches the `layout_footer_challenge_arena_home.csv` resource branch. | Challenge Arena home layout, based on the exact native literal. |
| 102 (`0x66`) | `setFooter` compares `w8` to `0x66` and reaches the `layout_footer_challenge_arena_shop.csv` branch. | Challenge Arena shop layout. |
| 103 (`0x67`) | `setFooter` compares `w8` to `0x67` and reaches the `layout_footer_challenge_arena_break.csv` branch. | Challenge Arena break layout. |

The first `updateFooter` block also uses a jump table when the global footer type is below 8. The table is indexed by the stored footer type and dispatches to separate native blocks. The table is evidence of a compact footer-state dispatcher, but the target blocks require a separate symbol-aware pass before naming each state.

## Shop archive cross-reference

Drive search found three private folders named `shop_top`:

- `1C7CPza7QNU87gM-uGLq-FyFIV55iLhCC`
- `1_GKIDRLkgmbgBToMLggsD5d5xK42kj6R`
- `1ooYXA1RXCHj8SQpRVKce3Q7SQjBdb3iM`

The connector exposed no child files for these folders, and a file-level search found no direct `layout_shop_topV2.csv` item. They remain archive leads. No file was treated as recovered and no substitute was introduced.

## Limits and preservation

The full `setFooter` decompilation remains a timeout. Ghidra output for the completed functions contains normal PIC and indirect-call warnings. Those warnings prevent assigning semantic names to provider callbacks without more call-site evidence. No APK, build, save, main branch, signer, package identity or safeguard was changed.

## Next bounded target

Resolve the below-8 footer jump-table destinations and inspect the data at the table's target blocks. Then attempt file-level recovery from the three `shop_top` archive parents if Drive exposes children. Keep all conclusions edition- and provenance-labeled.

