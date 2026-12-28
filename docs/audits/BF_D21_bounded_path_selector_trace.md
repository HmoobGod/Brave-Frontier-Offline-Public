# Brave Frontier Global — D21 bounded path and edition-selector trace

Date: 28 December 2026. Read-only continuation from D20.

## Verified native evidence

The verified library remains `/tmp/bfglobal.so`, SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

The exported symbol table provides stable bounded entry points:

| Symbol | ELF virtual address | Size |
|---|---:|---:|
| `GameScene::setFooter(int)` | `0x163503c` | 1280 |
| `GameScene::resetFooter()` | `0x1638bc8` | 472 |
| `ShopTopScene::downloadFiles()` | `0x1ad573c` | 192 |
| `ShopTopScene::initSubHeader()` | `0x1ad65a4` | 48 |
| `ShopExtTopScene::setLayoutControl(LayoutControl*)` | `0x1aca6f4` | 1448 |
| `ShopTopScene::initialize()` | `0x1ad580c` | 820 |
| `ShopTopScene::setLayoutControl(LayoutControl*)` | `0x1ad5b40` | 2520 |
| `ShopHelActionScene::setLayoutControl(LayoutControl*)` | `0x1acc2d8` | 1732 |
| `ShopHelFightScene::setLayoutControl(LayoutControl*)` | `0x1acce24` | 1732 |
| `ShopItemBoxExtScene::initialize()` | `0x1acd928` | 160 |
| `GameScene::updateFooter()` | `0x15feb30` | 7076 |

The native string pool directly contains these relevant names at file offsets:

- `footer_btn_summoner_home.png` — `0x234cea6`
- `footer_btn2_home.png` — `0x234cec3`
- `layout_shop_ext_top.csv` — `0x23665e9`
- `item_box_ext1.png` — `0x2366647`
- `layout_shop_topV2.csv` — `0x2366c50`
- `shop_top_btn_base.png` — `0x2366c6f`

These observations confirm native literal references, but they do not by themselves prove the final archive directory or edition selector.

## Ghidra boundary

A fresh headless import was started against the verified ARM64 library with bounded targets for `ShopTop`, `setFooter`, and `updateFooter`. The import/analyzer phase exceeded the bounded execution window before producing new decompiler output. Existing D4/D9 evidence and the symbol/string results above remain authoritative; no timeout was converted into a claim about path construction.

## Current conclusion

The correct lookup model remains:

1. Native scene selects a resource literal and possibly an edition/theme branch.
2. A path-building helper resolves the literal into an archive/runtime path.
3. The external pack can satisfy the basename only after that path is evidenced.
4. Unknown selectors and missing layouts must fail closed.

No edition selector or final ShopTop archive path is proven yet.

## Next bounded action

Use the stable exported symbol addresses to decompile only the small `downloadFiles`, `initialize`, `setLayoutControl`, and footer call blocks individually, with shorter timeouts and no whole-library reanalysis. Record any ADRP/ADD literal references and conditional branches as evidence.

No APK, native library, build, save, signer, package identity, or existing audit was changed.
