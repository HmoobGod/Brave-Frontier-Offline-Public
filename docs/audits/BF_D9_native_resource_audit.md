# Brave Frontier Global — D9 native resource dependency mapping

Date: 28 December 2026. Read-only continuation of D8. Verified ARM64 library SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Shop scene callers

Direct ARM64 ADRP/ADD resource references map the native callers below. APK membership was checked by exact basename across every ZIP path.

| Native caller | Referenced resources | APK status |
|---|---|---|
| `ShopTopScene::initialize()` | `layout_shop_topV2.csv` | Absent |
| `ShopTopScene::setLayoutControl()` | `shop_top_btn_base.png`, gem/unit/item/friend tab buttons, buy-item buttons, stamp button | All absent |
| `ShopExtTopScene::initialize()` | `layout_shop_ext_top.csv` | Absent |
| `ShopExtTopScene::setLayoutControl()` | `unit_box_ext1/2.png`, `item_box_ext1/2.png`, `friend_box_ext1/2.png` | Unit pair present. Item and friend pairs absent |
| `ShopHelActionScene::initialize()` | `layout_shop_hel_action.csv` | Absent |
| `ShopHelActionScene::setLayoutControl()` | `hel_action_label1/2.png` | Absent |
| `ShopHelFightScene::initialize()` | `layout_shop_hel_fight.csv` | Absent |
| `ShopHelFightScene::setLayoutControl()` | `hel_action_label1/2.png` | Absent |
| `ShopItemBoxExtScene::initialize()` | `layout_shop_item_box_ext.csv` | Absent |
| `ShopUnitBoxExtScene::initialize()` | `layout_shop_unit_box_ext.csv` | Absent |

The native library therefore retains direct references to all 12 missing shop PNGs and the missing shop layouts. Their absence from this APK is a packaging/resource-availability issue, not a false filename inference.

## Footer scene callers

| Native caller | Resource references | APK status |
|---|---|---|
| `GameScene::setFooter(int)` | `footer_btn2.png`, `footer_base2.png`, `guild_event_raid_footer_btn.png`, `layout_footerRaid.csv`, `layout_footer2.csv` | PNGs and `layout_footer2.csv` present. `layout_footerRaid.csv` absent |
| `GameScene::updateFooter()` | `layout_footer2.csv`, `layout_footerRaid.csv`, `layout_footerCampaing.csv`, footer button literals | `layout_footer2.csv` present. Raid/campaign CSVs and most named footer buttons absent |
| `GameScene::resetFooter()` | `layout_footer2.csv` | Present |
| `GameScene::setFooterControl(LayoutControl*)` | ordinary shop and Challenge Arena footer button resources | Absent by exact basename |

Verified APK hashes:

- `assets/footer_btn2.png` — 117,775 bytes, SHA-256 `f578d9b2ab2d7167832002cdd04376000cec1f6f91f6d5c878e9fbfa7875a61b`
- `assets/footer_base2.png` — 67,125 bytes, SHA-256 `d2020b2f3ba69ec60d6571c1c013444dc62a098d42c84cf6a72032805e57aa40`
- `assets/guild_event_raid_footer_btn.png` — 61,495 bytes, SHA-256 `7d2155485ab4a67c894652fdc69f8468887f952e4c7767768a2c5cb2d4a4c065`
- `assets/layout_footer2.csv` — 251 bytes, SHA-256 `6a777f95ce3b58ace30eaaf0e4df774624198eee05210a933a632b6b03cd5107`
- `assets/unit_box_ext1.png` — 11,303 bytes, SHA-256 `48d0d0a831582861be5ab70fc056952ec0739294d003aa3a38c1aadd0f332`
- `assets/unit_box_ext2.png` — 11,052 bytes, SHA-256 `01db339d94fe729b360600d2fe1d3955a61dd7709f90c5c2aa457153c8fbc683`

## External archive separation

The three Drive `shop_top` folders contain the 12 missing PNGs plus the two APK-matching unit-box PNGs. The archive files are external to this APK even when their names are native-referenced. No archive file was inserted into any build.

## Preservation and limits

This is static dependency mapping only. No APK, build, save, main branch file, signer, package identity or safeguard was changed. `layout_shop_topV2.csv`, the 12 missing shop PNGs, and `layout_footerRaid.csv` remain unavailable as APK members.

