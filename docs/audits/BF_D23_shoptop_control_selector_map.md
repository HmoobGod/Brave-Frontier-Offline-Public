# Brave Frontier Global — D23 bounded ShopTop control-selector map

Date: 28 December 2026. Read-only continuation from D22 commit `dfdf919be1d32a6ee4f85465d03d37560b5ffed8`.

## Confirmed selector evidence

| Selector evidence | Meaning | Confidence |
|---|---|---|
| 8-byte literal `0x657361625f6e7462` | Little-endian `btn_base` control identifier | Direct decompiler evidence |
| Control-name length `0x8` | Dispatch branch containing `btn_base` | Direct decompiler evidence |
| Repeated lengths `0xc`, `0x10`, `0xd` | Additional ShopTop layout-control dispatch buckets | Direct decompiler evidence; names unresolved |
| `shop_top_btn_base.png` literal | Native resource name associated with ShopTop base control family | D9/D21 native string evidence |

## Bounded resource-family map

| Native caller | Resource family | Selector status | Archive path status |
|---|---|---|---|
| `ShopTopScene::setLayoutControl()` | ShopTop base/tab/button controls | `btn_base` confirmed; other control IDs unresolved | Unresolved |
| `ShopTopScene::initialize()` | `layout_shop_topV2.csv` | Scene initialization branches confirmed | Unresolved |
| `ShopExtTopScene::setLayoutControl()` | `item_box_ext1/2.png`, `friend_box_ext1/2.png` | Caller confirmed; exact control IDs unresolved | Unresolved |
| `ShopHelActionScene::setLayoutControl()` | helper/action family | Caller confirmed; exact control IDs unresolved | Unresolved |
| `ShopHelFightScene::setLayoutControl()` | helper/fight family | Caller confirmed; exact control IDs unresolved | Unresolved |
| `ShopItemBoxExtScene::initialize()` | item-box extension family | Function timed out in D22 | Unresolved |

## What this proves

The native engine dispatches ShopTop layout controls by string-like identifiers and includes a concrete `btn_base` branch. It does not yet prove a final archive directory, theme/edition selector, or that a Drive-only PNG can be substituted at that point.

## What remains unresolved

- Names for the `0xc`, `0x10`, and `0xd` control buckets.
- The path-building helper between the native literal and archive lookup.
- Any edition/theme selector controlling footer or ShopTop variants.
- `GameScene::setFooter(int)` and `ShopItemBoxExtScene::initialize()` decompilation.

## Safety disposition

The D19 external pack remains exact and external. The lookup harness must continue to fail closed on unknown selectors and unresolved paths. No APK, native library, build, save, signer, package identity, or existing audit was changed.
