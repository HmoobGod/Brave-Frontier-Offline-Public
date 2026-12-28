# Brave Frontier Global — D8 helper verification and shop resource audit

Date: 28 December 2026. Read-only continuation of D7. Verified ARM64 library SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Helper-role verification through additional call sites

The following call counts were collected from the verified library's named native ranges:

| Helper | HomeScene2 initialize | HomeScene2 setUnitImage | GameScene updateFooter | GameScene resetFooter | ShopTop initialize | Verification |
|---:|---:|---:|---:|---:|---:|---|
| `0xc4dbb0` | 28 | 2 | 10 | 1 | 0 | Repeated size-based allocation across Home and Footer supports the allocator role. |
| `0xc52840` | 48 | 11 | 31 | 3 | 5 | Repeated ownership-flag cleanup supports temporary string/buffer release. |
| `0xc2e550` | 0 | 0 | 4 | 1 | 0 | Restricted recurrence in Footer lifecycle supports collection/descriptor construction. |
| `0xc84ca0` | 0 | 0 | 4 | 1 | 0 | Restricted recurrence and three-argument insertion pattern support collection association. |
| `0xc5e4a0` | 0 | 0 | 4 | 1 | 0 | Restricted recurrence with `this + 0x208` supports scene attachment. |
| `0xc43800` | 0 | 0 | 4 | 1 | 0 | Paired with attachment and cleanup, supporting temporary object release. |
| `0xc31dc0` | 0 | 0 | 4 | 1 | 0 | Paired with allocation before object population, supporting initialization. |
| `0xc57590` | 0 | 0 | 11 | 0 | 3 | Common UI/footer refresh helper used in Footer and Shop. |
| `0xc57870` | 0 | 0 | 11 | 0 | 3 | Common UI/footer refresh helper used in Footer and Shop. |
| `0xc6a830` | 0 | 0 | 11 | 0 | 3 | Common UI/footer refresh helper used in Footer and Shop. |
| `0xc2ff40` | 0 | 0 | 11 | 0 | 0 | Footer-only repeated UI/value helper in the bounded ranges. |
| `0xc60880` | 4 | 0 | 0 | 0 | 0 | Home recurrence supports a provider/feature lookup role. The type-41 block combines it with selector `9` and an indirect callback. |

The binary does not retain reliable names for these internal addresses. The roles above are evidence-based descriptions and are intentionally not presented as recovered C++ symbol names.

## APK resource catalog cross-reference

The exact basename search across every APK ZIP path found:

| Native/Drive asset family | APK result |
|---|---|
| `unit_box_ext1.png` | Present at `assets/unit_box_ext1.png`, SHA-256 `48d0d0a831582861be5ab70fc056952ec0739294d003aa3a38a38c1aadd0f332` |
| `unit_box_ext2.png` | Present at `assets/unit_box_ext2.png`, SHA-256 `01db339d94fe729b360600d2fe1d3955a61dd7709f90c5c2aa457153c8fbc683` |
| `item_box_ext1/2.png` | Absent by exact basename |
| `friend_box_ext1/2.png` | Absent by exact basename |
| `buy_bundle1/2.png` | Absent by exact basename |
| `buy_coin1/2.png` | Absent by exact basename |
| `hel_action1/2.png` | Absent by exact basename |
| `hel_fight1/2.png` | Absent by exact basename |

The APK contains only these related path matches: `assets/home_exchange_guildshop_icon1.png`, `assets/home_exchange_guildshop_icon2.png`, and the two `unit_box_ext` files. No path variant containing `shop`, `buy_bundle`, `buy_coin`, `friend_box_ext`, `hel_action`, `hel_fight`, or `item_box_ext` was found beyond those results.

The native `.so` string catalog independently contains `unit_box_ext1/2.png`, `item_box_ext1/2.png`, and `friend_box_ext1/2.png`, along with `layout_shop_ext_top.csv` and `ShopExtTopScene`. This confirms the missing item/friend files are native-referenced resources. The twelve Drive PNGs remain external archive assets, not APK members.

## Preservation and limits

No APK, build, save, main branch file, signer, package identity or safeguard was changed. `layout_shop_topV2.csv` remains unavailable. Internal helper names remain stripped, but their call roles have now been verified across independent native call sites.

