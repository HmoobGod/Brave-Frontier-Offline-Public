# Brave Frontier Global — D3 bounded native recovery

Date: 28 December 2026. Read-only continuation of D2 against ARM64 `libgame.so` SHA-256 `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`.

## Bounded footer recovery

`GameScene::setFooter(int)` receives the requested footer type in `w1`, copies it to the instance/global footer-type slot, then exits early when the current type is unchanged. The native branch structure is:

| Condition observed in ARM64 | Resource family selected or referenced | Confidence |
| --- | --- | --- |
| current type `5` | `footer_btn2.png`, `footer_btn2.plist`, `footer_base2.plist` | Direct resource references. The game-mode name is not proven by the binary alone. |
| feature flag nonzero and current type `4` | campaign/raid footer resource path, including `footer_btn_campaing.plist` and `layout_footerCampaing.csv` references | Direct branch condition and resource literals. Exact flag meaning remains unresolved. |
| current type `7` | raid footer resource path, including `guild_event_raid_footer_btn.plist` and `layout_footerRaid.csv` references | Direct branch condition and resource literals. Exact mode label remains unresolved. |
| current type `101` | `layout_footer_challenge_arena_home.csv` | Direct comparison and literal reference. |
| current type `102` | `layout_footer_challenge_arena_shop.csv` | Direct comparison and literal reference. |
| current type `103` | `layout_footer_challenge_arena_break.csv` | Direct comparison and literal reference. |
| current type `5` in the later dispatch block | `layout_footer2.csv` | Direct comparison and literal reference. |
| other values | fallback resource construction and ordinary footer path | Native fallback exists, but complete behavior is still bounded by unresolved helper calls. |

The setter also walks a collection of footer controls and refreshes the control associated with each item. It compares the control's stored value against the active footer object before returning. This supports a conditional footer-control model. It does not prove which footer is visible in every scene.

`GameScene::updateFooter()` contains additional conditional branches for values `0x29` (41), `0x2a` (42), and `0x63` (99), plus callbacks through indirect function pointers. Those values are recorded as native constants only. They are not assigned scene names without matching call-site or data evidence.

## Home bounded recovery

The full `HomeScene2::initialize()` remains too large for a reliable whole-function decompilation. Existing isolated output confirms it contains multiple resource and state branches. The direct address pair at `0x16e972c` still resolves to `layout_home2.csv`. `setUnitImage` directly references `home_character_frame_bg.png` and `party_frame`. `getPartyUnitList` has a decompiled loop from index zero through index four.

The D3 method therefore keeps the five-slot native observation separate from the project's six-owned-unit design. No source or runtime change was made.

## Missing layout cross-reference

The native library exposes 475 distinct `layout_*.csv` literals. The APK has 42 case-sensitive basename matches and 433 without direct basename matches. All 15 `layout_shop*.csv` literals lack direct APK basename matches. Native `ShopTopScene::initialize()` still references `layout_shop_topV2.csv` at `0x1ad5894`, proving the scene expects it, while not proving where the bytes are packaged at runtime.

Drive search found three private folders named `shop_top`. The connector returned no child entries for those folders, so they are archive leads only. No asset was copied, substituted or declared recovered.

## Decompilation status and limits

Bounded slices completed for `GameScene::updateFooter`, `GameScene::resetFooter`, `ShopTopScene::initialize`, `HomeScene2::setUnitImage`, `HomeScene2::getPartyUnitList`, and related Home methods. The complete `setFooter`, full Home initialization and some layout-control paths still time out or produce incomplete control-flow warnings. Indirect helper calls and 341 unresolved external symbols prevent reliable high-level naming of every branch.

## Next bounded target

Recover only the call blocks surrounding the `0x29`, `0x2a`, `0x63`, `101`, `102`, and `103` comparisons, then correlate their caller names and resource literals. Separately inspect the three Drive `shop_top` folders through a file-level search if the connector exposes their contents. Preserve all existing builds, saves, package identity, signer and safeguards.

