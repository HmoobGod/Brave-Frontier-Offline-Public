# Brave Frontier Global — D2 native engine audit

Date: 28 December 2026. Scope: read-only static analysis of the verified Global ARM64 `libgame.so`.

## Inputs and preservation

The APK input is the private Drive file `sg.gumi.bravefrontier-2.19.6.0.11014182.apk`. Its ZIP CRC test passed. The embedded ARM64 library remains byte-identical to the D1 input, SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`. The APK SHA-256 is `346d29478b3a2a8246c79267abf7c5d9e1e785b10d63677dbdf93fb14d139bf9`. No APK, build, save, or main-branch file was modified.

Ghidra 12.2 with JDK 25 imported the AArch64 ELF. Targeted decompilation was run against the existing D1 project and isolated bounded function slices. This is static evidence only. The game was not executed.

## Confirmed resource relationships

| Native area | Evidence | Result |
| --- | --- | --- |
| `HomeScene2::initialize()` at ELF `0x16e94dc` | ARM64 ADRP/ADD pair at `0x16e972c` | Loads `layout_home2.csv`. |
| `HomeScene2::setUnitImage(int,float,float,int)` at `0x16eb1c0` | Resource address pairs at `0x16eb218` and `0x16eb334` | References `home_character_frame_bg.png` and `party_frame`. |
| `HomeScene2::getPartyUnitList()` at `0x16f2f3c` | Decompiled bounded loop | Index begins at zero and terminates at five. This is a five-slot query. It does not prove that every slot is populated or that no other UI layer exists. |
| `GameScene::setFooter(int)` at `0x163503c` | Direct address pairs in the function | References `footer_btn.png`, `footer_btn.plist`, `footer_btn2.png`, `footer_btn2.plist`, `layout_footerCampaing.csv`, `layout_footerRaid.csv`, `layout_footer_challenge_arena_home.csv`, `layout_footer_challenge_arena_break.csv`, `layout_footerAnother.csv`, `layout_footer_challenge_arena_shop.csv`, and `layout_footer2.csv`. |
| `GameScene::updateFooter()` at `0x15feb30` | Direct address pairs | References `layout_footer2.csv`, `layout_footerAnother.csv`, and several footer button resource names. |
| `GameScene::resetFooter()` at `0x1638bc8` | Direct address pair | References `footer_btn.png`, its plist, and `layout_footer2.csv`. |
| `ShopTopScene::initialize()` at `0x1ad580c` | ARM64 ADRP/ADD pair at `0x1ad5894` | Loads `layout_shop_topV2.csv`. This is native evidence for the Global Shop scene. |

## Home layout evidence

The bundled `assets/layout_home2.csv` contains 28 rows. Its five portrait regions are 128 by 350 at x positions 0, 128, 256, 384, and 512 with y 161. It also contains a 640 by 356 `party_frame`, a ticker, page marker, mission, notice, present, exchange and overlay-menu regions. These measurements describe the CSV layout and do not by themselves prove runtime visibility or draw order.

The APK includes both `assets/character_frame.png` and `assets/home_character_frame_bg.png`. The D2 native references specifically identify the latter and `party_frame` from `setUnitImage`. The active use of `character_frame.png` remains unresolved.

## Asset inventory update

The D1 inventory contains 475 distinct `layout_*.csv` literals from the native library. Case-sensitive basename matching found 42 in the APK and 433 without a matching APK basename. The 15 Shop layout literals have no direct APK basename matches, including `layout_shop_topV2.csv`, despite the native ShopTop reference. This is an asset-packaging or external-resource question, not proof that the files are unavailable. The inventory CSV remains the authoritative row-level record.

## Decompilation limits

The following bounded outputs completed: `AnotherHomeScene::initialize`, `HomeScene2::setUnitImage`, `HomeScene2::getPartyUnitList`, `HomeScene2::downloadFiles`, `HomeScene2::touchEnded2`, `GameScene::resetFooter`, `GameScene::updateFooter`, and `ShopTopScene::initialize`. Full decompilation timed out for the larger Home initialization, Home layout-control setter, and Footer setter. Isolated slices produced partial pseudocode with bad-control-flow warnings in some raw-binary imports. Those functions require smaller basic-block slices or symbol-aware ELF analysis before making behavioral claims.

## D3 targets

1. Split the timed-out functions at direct call boundaries and recover bounded blocks.
2. Resolve the footer selection condition using `setFooter`, `updateFooter`, and `resetFooter` together.
3. Compare native resource literals against APK paths, private Drive archives and community data with edition and provenance labels.
4. Preserve the five-slot native observation separately from the current six-owned-unit design.

