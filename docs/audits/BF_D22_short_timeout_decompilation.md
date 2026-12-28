# Brave Frontier Global — D22 short-timeout individual decompilation

Date: 28 December 2026. Read-only continuation from D21.

## Decompilation results

Ghidra headless import used `-noanalysis` and targeted only eight exported symbols. Results:

| Function | Result |
|---|---|
| `ShopTopScene::initialize()` | Decompiled |
| `ShopTopScene::setLayoutControl(LayoutControl*)` | Decompiled |
| `ShopExtTopScene::setLayoutControl(LayoutControl*)` | Decompiled |
| `ShopHelActionScene::setLayoutControl(LayoutControl*)` | Decompiled |
| `ShopHelFightScene::setLayoutControl(LayoutControl*)` | Decompiled |
| `ShopItemBoxExtScene::initialize()` | Timeout |
| `GameScene::setFooter(int)` | Timeout |
| `GameScene::updateFooter()` | Decompiled |

## New bounded evidence

`ShopTopScene::setLayoutControl()` contains a concrete control-name branch. The decompiler reconstructs an eight-byte comparison against `0x657361625f6e7462`, which is little-endian storage for the control identifier `btn_base`. The branch then constructs the associated UI object and submits it through the layout-control helpers.

This proves a ShopTop control selector, but it is not proof that `shop_top_btn_base.png` is loaded from a particular archive directory. The resource path remains a separate unresolved layer.

The same function contains repeated bounded selector branches for control-name lengths and IDs, including lengths `0x8`, `0xc`, `0x10`, and `0xd`. These are layout-control dispatch conditions, not yet edition selectors.

`ShopTopScene::initialize()` decompiled successfully and retains multiple bounded state/ID branches. No unsupported path or edition claim was made from those branches.

## Timeout handling

The two large functions (`GameScene::setFooter(int)` and `ShopItemBoxExtScene::initialize()`) exceeded the eight-second individual decompiler timeout. They remain bounded follow-up targets and were not treated as failures of the native engine or evidence of absent code.

## Current conclusion

We now have one concrete ShopTop control selector (`btn_base`) and successful decompilation of the primary ShopTop and helper layout functions. Final archive path construction and edition/theme selectors remain unproven. The external pack must continue to use exact-basename/hash validation until those layers are recovered.

No APK, native library, build, save, signer, package identity, or existing audit was changed.
