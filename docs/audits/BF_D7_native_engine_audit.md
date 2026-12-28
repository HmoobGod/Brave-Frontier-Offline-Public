# Brave Frontier Global — D7 helper call-role mapping

Date: 28 December 2026. Read-only continuation of D6. Verified ARM64 `libgame.so` SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Stripped helper roles

The type-2 raid block at `0x15ff188` and type-7 campaign block at `0x15ff544` call internal functions at `0x0c...` that have no reliable exported C++ names. Their roles below are derived from argument patterns, return use, repeated call sites, and bounded Ghidra output.

| Helper address | Observed role | Confidence |
|---:|---|---|
| `0xc4dbb0` | Size-based object allocation. Calls pass sizes such as `0x20`, `0x30` and `0x38`, followed by initialization and later release. | High |
| `0xc31dc0` | Initialization of an allocated footer/control object before it is populated. | Medium |
| `0xc84ca0` | Inserts or associates a prepared resource/control value with the active collection. It receives the active collection, allocated object and selected string/value. | Medium |
| `0xc5e4a0` | Attaches a prepared control/resource object to the scene container at `this + 0x208`. | High |
| `0xc43800` | Releases a temporary object after scene attachment or collection insertion. | High |
| `0xc52840` | Releases temporary owned string/buffer storage when the small-string flag indicates heap ownership. | High |
| `0xc2e550` | Builds or retrieves the footer resource/control collection from a compact descriptor. Its return is iterated as a pointer range in `resetFooter` and the footer blocks. | Medium-high |
| `0xc6e8c0` + `0xc1afd0` | Global manager/event lookup followed by selector dispatch. The pair is used with selectors `0x41` and `0x42` around footer updates. | Medium-high |
| `0xc60880` + `0xc13a10` | Provider lookup with selector `9` and indirect method invocation for the type-41 gated path. | Medium |
| `0xc4b2a0` | Provider/status predicate used to decide whether the special update continues. | Medium |
| `0xc57590`, `0xc57870`, `0xc6a830`, `0xc2ff40`, `0xc69c90` | Repeated footer-control/UI refresh helpers in the type-2, type-7 and common type-99 paths. Exact individual API names remain unavailable from the stripped binary. | Medium |

These labels describe behavior observed in the binary. They are not replacement source names.

## Type-specific resource mapping

- Type 2 enters `0x15ff188`, loads `layout_footerRaid.csv`, and uses the raid footer control path.
- Type 7 enters `0x15ff544`, loads `layout_footerCampaing.csv`, and uses campaign footer buttons including `footer_btn35`, `footer_btn32`, `footer_btn13`, `footer_btn5`, `footer_btn6`, and `footer_btn3`.
- Both blocks iterate footer controls and attach them to the active scene container. Type 7 reaches the later type-99 normalization logic.

## Shop PNG cross-reference

The three Drive `shop_top` folders contain the same 14 files and byte sizes. Hashes below are from the first folder. The APK was checked by exact basename under every ZIP path.

| PNG | Drive SHA-256 | APK match |
|---|---|---|
| `buy_bundle1.png` | `d4e057a8c059f60d5216d19ebef1512a79070a0d044c056c48ac2bf7fab2c257` | none |
| `buy_bundle2.png` | `b08e09396210d19a7a11215eac8e92b244e6222072488bf927cd82a35e6ab349` | none |
| `buy_coin1.png` | `ebbbd32d98dd209e8253c4d3411527b7c322c8ca9d72c40ea2bf34b66ab50e12` | none |
| `buy_coin2.png` | `60503e31b2becbd82ef5de0743c589e6d2ad8e948756fedcf51d0a4f60736a36` | none |
| `friend_box_ext1.png` | `6f3d2e74656b61d741420b58b58137e0fac1037535ada32fe64c815026541dde` | none |
| `friend_box_ext2.png` | `969565e341fe1538e7a673aafb06e0356c0cd29352f26620ad4230171a501989` | none |
| `hel_action1.png` | `e07608d1c9c80dea6a49953a7ffcd3a7a00ce3f92dd2d5ff5bea7d2c99cd2e2c` | none |
| `hel_action2.png` | `6c2227c07a77fa068f30af579a60620adf851ebabad08e1c38e3c415d4ae5c92` | none |
| `hel_fight1.png` | `a86a29279a84844d132de38c6221e37e10d9feb5a40c35d61d6099f4e185506a` | none |
| `hel_fight2.png` | `53b492d2a9f245959ca9870d85204431bb115d5cbac391e132615a0b9ce3d0f9` | none |
| `item_box_ext1.png` | `1075c3887ecd245427a0f2b3db3d5b9ff0f02c98f05df275b305bb3dd9b4e131` | none |
| `item_box_ext2.png` | `2c0c8ddbacd747010028ec5613a735e338a2f7f57b9c95bc8da363f412b5ded8` | none |
| `unit_box_ext1.png` | `48d0d0a831582861be5ab70fc056952ec0739294d003aa3a38c1aadd0f332` | `assets/unit_box_ext1.png`, exact hash |
| `unit_box_ext2.png` | `01db339d94fe729b360600d2fe1d3955a61dd7709f90c5c2aa457153c8fbc683` | `assets/unit_box_ext2.png`, exact hash |

The 12 remaining shop PNGs are present in Drive archives but absent from this APK by exact basename. The missing `layout_shop_topV2.csv` is still not recovered.

## Preservation

No APK, build, save, main branch file, signer, package identity or safeguard was changed. Findings remain static-analysis evidence only.

