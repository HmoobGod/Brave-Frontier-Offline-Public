# Brave Frontier Global — D10 resource provenance and recovery matrix

Date: 28 December 2026. Read-only continuation of D9. Verified ARM64 `libgame.so` SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Status definitions

- **APK exact** means the Drive archive byte hash exactly matches an APK member.
- **APK different** means the basename exists in both places but the bytes or size differ.
- **Drive recoverable** means Drive provides a complete file with a verified SHA-256, while the APK has no exact member.
- **Unavailable** means no complete byte source was found in the checked Drive locations.

## Shop resources

The three `shop_top` folders contain the same 14 files. Their shared archive hashes are listed below.

| Resource | Drive SHA-256 | APK status |
|---|---|---|
| `buy_bundle1.png` | `d4e057a8c059f60d5216d19ebef1512a79070a0d044c056c48ac2bf7fab2c257` | Drive recoverable |
| `buy_bundle2.png` | `b08e09396210d19a7a11215eac8e92b244e6222072488bf927cd82a35e6ab349` | Drive recoverable |
| `buy_coin1.png` | `ebbbd32d98dd209e8253c4d3411527b7c322c8ca9d72c40ea2bf34b66ab50e12` | Drive recoverable |
| `buy_coin2.png` | `60503e31b2becbd82ef5de0743c589e6d2ad8e948756fedcf51d0a4f60736a36` | Drive recoverable |
| `friend_box_ext1.png` | `6f3d2e74656b61d741420b58b58137e0fac1037535ada32fe64c815026541dde` | Drive recoverable |
| `friend_box_ext2.png` | `969565e341fe1538e7a673aafb06e0356c0cd29352f26620ad4230171a501989` | Drive recoverable |
| `hel_action1.png` | `e07608d1c9c80dea6a49953a7ffcd3a7a00ce3f92dd2d5ff5bea7d2c99cd2e2c` | Drive recoverable |
| `hel_action2.png` | `6c2227c07a77fa068f30af579a60620adf851ebabad08e1c38e3c415d4ae5c92` | Drive recoverable |
| `hel_fight1.png` | `a86a29279a84844d132de38c6221e37e10d9feb5a40c35d61d6099f4e185506a` | Drive recoverable |
| `hel_fight2.png` | `53b492d2a9f245959ca9870d85204431bb115d5cbac391e132615a0b9ce3d0f9` | Drive recoverable |
| `item_box_ext1.png` | `1075c3887ecd245427a0f2b3db3d5b9ff0f02c98f05df275b305bb3dd9b4e131` | Drive recoverable |
| `item_box_ext2.png` | `2c0c8ddbacd747010028ec5613a735e338a2f7f57b9c95bc8da363f412b5ded8` | Drive recoverable |
| `unit_box_ext1.png` | `48d0d0a831582861be5ab70fc056952ec0739294d003aa3a38c1aadd0f332` | APK exact at `assets/unit_box_ext1.png` |
| `unit_box_ext2.png` | `01db339d94fe729b360600d2fe1d3955a61dd7709f90c5c2aa457153c8fbc683` | APK exact at `assets/unit_box_ext2.png` |

Native callers are `ShopTopScene`, `ShopExtTopScene`, `ShopHelActionScene`, `ShopHelFightScene`, `ShopItemBoxExtScene` and `ShopUnitBoxExtScene`. `layout_shop_topV2.csv`, `layout_shop_ext_top.csv`, `layout_shop_hel_action.csv`, `layout_shop_hel_fight.csv`, `layout_shop_item_box_ext.csv` and `layout_shop_unit_box_ext.csv` remain unavailable as complete bytes.

## Footer resources

The checked Drive `footer` folders include these exact files. The first rich folder is `1F12qNSxr-dZoiJgDJMUFlWLpSGXatnBZ`. Several duplicate footer folders contain the same archive set.

| Resource | Drive SHA-256 | APK status |
|---|---|---|
| `footer_base.plist` | `26d48b2a258a5b331a0724a9b7590e598613c11aac130d17c61ff6a8b94ca1cc` | APK exact |
| `footer_base.png` | `99a7c18966f3dc5787d90a01caf89ccb19113298c6a2f2a433bdcce0f15d9295` | APK different. APK hash `78294b3bbbfa1b74e29045cb3e033db7f8f092e05849ea86d1f288c601391d30` |
| `footer_base2.png` | `d2020b2f3ba69ec60d6571c1c013444dc62a098d42c84cf6a72032805e57aa40` | APK exact |
| `footer_btn.plist` | `524775f93c135ddebc2364ec0a4b04ff694b800a496a9ce143f1fea3a42546af` | APK exact |
| `footer_btn.png` | `8b333985e343ee968579f0859afd43fafeff633d9dc1bdeb56fd6f24a813d1ce` | APK exact |
| `footer_btn2.png` | `f578d9b2ab2d7167832002cdd04376000cec1f6f91f6d5c878e9fbfa7875a61b` | APK exact |
| `footer_btn_campaing.plist` | `82f26649893ff0dfb846ce997d1db1ce438717dc194f045b8860bfee35ca82cb` | APK exact |
| `footer_btn_campaing.png` | `1c665c3e85a78db0fb514a332b89a9fad94d38c8f609ea3db757d4d44fa91937` | APK exact |
| `footer_btn_summoner_home.png` | `b203b3c9dea0f9370fb0560eabbc495b6189d28cea0e7e17fbbd8dd168a39b44` | Drive recoverable |
| `footer_btn2_home.png` | `22ed0eae20ba7f4d22b1bde62408f8d031a987f993eecdb0ab62222d73bbea76` | Drive recoverable |
| `footer_btn2_summoner_woman.png` | `93605e21e74f22e008e6461683c4ec270f127ed5b061b6cdb501e26942ff3e37` | Drive recoverable |
| `footer_btn3.png` | `3966943b7b984d65fd8aab2635a35d24498b9abc04cc92cb9d26835b31df092b` | Drive recoverable |

`layout_footer2.csv` is APK exact with SHA-256 `6a777f95ce3b58ace30eaaf0e4df774624198eee05210a933a632b6b03cd5107`. `layout_footerRaid.csv` and `layout_footerCampaing.csv` remain unavailable as complete bytes, even though the native code references them.

## Recovery conclusion

Drive provides exact, hash-verified recovery bytes for all 12 missing shop PNGs and four footer-only PNG variants. Eight footer assets are already exact APK members. `footer_base.png` requires edition-aware handling because the Drive and APK files differ. No asset was copied into a build during this audit.

## Preservation

No APK, build, save, main branch file, signer, package identity or safeguard was changed. This matrix is provenance documentation only.

