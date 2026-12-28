# Brave Frontier Global — D6 bounded footer call-graph recovery

Date: 28 December 2026. Read-only continuation of D5. Verified ARM64 library SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Footer state resolution

The corrected jump table at raw `0x2348fa0` dispatches from base `0x15febc4`. Bounded ARM64 call blocks and resource literals resolve the previously unnamed dedicated states:

| Footer type | Target block | Native resource evidence | Resolved role |
|---:|---:|---|---|
| 2 | `0x15ff188` | `layout_footerRaid.csv`, `footer_btn1` and a `footer_btn_summoner_home.png` reference | Raid footer family |
| 5 | `0x15fec84` | The block reaches the distinct type-42 (`0x2a`) provider/state check | Dedicated type-5 update family, exact public label unresolved |
| 7 | `0x15ff544` | `layout_footerCampaing.csv`, plus `footer_btn35`, `footer_btn32`, `footer_btn13`, `footer_btn5`, `footer_btn6`, and `footer_btn3` | Campaign footer family |

Types 1, 3, 4 and 6 all point to the common fallback block `0x15ffc2c`. Type 0 enters the function's default dispatch region. Types 101–103 remain outside this table and select Challenge Arena home, shop and break layouts in `setFooter`.

The direct helper calls inside these blocks are mostly stripped internal addresses. They can be named by address and call role, but the binary does not retain a reliable C++ symbol for every helper. The enclosing named native function is `GameScene::updateFooter()`. I did not invent names for stripped callees.

## Bounded call-block details

- Type 2 starts at `0x15ff188`, creates the raid-footer layout/control path, checks control collection state and then reaches the type-41 gated branch at `0x15ff254`.
- Type 7 starts at `0x15ff544`, loads campaign layout data, walks footer controls, handles a result value of `3`, and then enters the later type-99 normalization blocks.
- The common fallback at `0x15ffc2c` repeatedly compares the active value with `0x63` and updates the footer controls. This is the strongest evidence for type 99 as a fallback/sentinel-like update state.
- `GameScene::setFooter(int)` still contains direct resource dispatch for the same families and the Challenge Arena layouts. Its whole-function decompilation remains too large for a reliable single pass.

## `shop_top` archive inspection

All three Drive folders were fetched and inspected:

| Folder | Files | Common contents |
|---|---:|---|
| `1C7CPza7QNU87gM-uGLq-FyFIV55iLhCC` | 14 | Same 14 PNG names and byte sizes as the other folders |
| `1_GKIDRLkgmbgBToMLggsD5d5xK42kj6R` | 14 | Same 14 PNG names and byte sizes as the other folders |
| `1ooYXA1RXCHj8SQpRVKce3Q7SQjBdb3iM` | 14 | Same 14 PNG names and byte sizes as the other folders |

The shared names are `buy_bundle1/2.png`, `buy_coin1/2.png`, `friend_box_ext1/2.png`, `hel_action1/2.png`, `hel_fight1/2.png`, `item_box_ext1/2.png`, and `unit_box_ext1/2.png`. The folders do not contain `layout_shop_topV2.csv` or any CSV. They are therefore confirmed visual-resource archives, not a recovery of the missing shop layout file.

## Preservation and limits

Ghidra 12.2 imported the verified ELF and completed the bounded `updateFooter`, `resetFooter` and `ShopTopScene::initialize` work. No APK, build, save, main branch file, signer, package identity or safeguard was changed. The unresolved items are stripped helper names, the full `setFooter` timeout, and the absent `layout_shop_topV2.csv` bytes.

## Next target

Build a small address-to-call-role map for the type-2 and type-7 helper targets, then cross-reference the 14 recovered shop PNGs against the APK's asset paths and hashes. Keep the missing CSV explicitly marked unavailable until its bytes are found.

