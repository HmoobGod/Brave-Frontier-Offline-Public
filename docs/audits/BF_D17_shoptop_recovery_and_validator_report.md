# Brave Frontier Global — D17 ShopTop recovery and external-pack validator

Date: 28 December 2026. Read-only continuation from D16 commit `dfc14ca531411c75601b55788e925f0354bc30cb`.

## Exact-name recovery result

Exact Drive searches for the unresolved native names returned no standalone matching files:

- `shop_top_btn_base.png`, `shop_top_btn_gem.png`, `shop_top_btn_unit.png`, `shop_top_btn_item.png`
- `shop_top_btn_friend.png`, `shop_top_btn_buy_item.png`, `shop_top_btn_stamp.png`
- `layout_shop_topV2.csv`, `layout_shop_ext_top.csv`, `layout_shop_hel_action.csv`, `layout_shop_hel_fight.csv`
- `layout_shop_item_box_ext.csv`, `layout_shop_unit_box_ext.csv`
- `layout_footerRaid.csv`, `layout_footerCampaing.csv`

Broader Drive searches found only the three known `shop_top` folders, prior audit documents, and two `2022APR03-FULL-GL.txt` copies. The available asset-structure reference documents broad groups such as `bundleshop`, `common`, and `footer`, but do not provide exact recoverable bytes for these names. Status remains unresolved; no substitute or inferred coordinate was accepted.

## External-pack validator

Added `tools/validate_external_pack.py`. It is read-only and requires the D15 CSV plus a pack directory. For every allowlisted file it checks exact basename, byte size, and SHA-256; it reports `missing`, `size_mismatch`, `sha256_mismatch`, or `ok`. Unexpected files are reported and make the overall result fail. It never writes to the pack, APK, saves, or build outputs.

Example:

```text
python tools/validate_external_pack.py BF_D15_recovery_manifest.csv /path/to/external-pack
```

The validator is deliberately independent of the native engine. This makes the external pack testable before any loader integration or signed APK work.

## Safety disposition

No APK, native library, build, save, signer, package identity, or existing audit was changed. ShopTop button art and layout CSVs remain evidence gaps. The next bounded step is to run the validator against a locally assembled copy of the 16 D15 files, then separately resolve native path construction for any newly recovered exact-name asset.
