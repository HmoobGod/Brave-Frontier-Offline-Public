# Brave Frontier Global — D16 bounded resource-loader and ShopTop recovery report

Date: 28 December 2026. Read-only continuation from D15 commit `26bc8937fc6d7ced19db6efa60dd6dc60d8c6f8d`.

## Result

The D15 manifest remains the authoritative inventory for 4 Drive-only footer variants and 12 external shop PNGs. The three duplicate `shop_top` Drive folders contain the same 12 PNG basenames and byte sizes; their previously recorded SHA-256 values are consistent. No APK member exists for any of those 16 exact basenames.

The public repository contains no `shop_top` code-search hit that recovers the missing button art or layout CSV bytes. Therefore no asset, coordinate, or path was invented.

## Bounded external-loader contract

This is a planning boundary only; no loader was injected into the APK.

1. Input is a separately versioned external pack, never an APK replacement.
2. Each file is accepted only when basename, expected byte size, and D15 SHA-256 match.
3. Lookup is allowlisted to the 16 D15 entries. Unknown names fail closed.
4. Footer lookups are scoped to the `GameScene::setFooter(int)` / `GameScene::updateFooter()` family.
5. Shop lookups are scoped to the mapped Shop scene families (`BundlePurchaseScene`, `ShopBuyCoinScene`, `ShopExtTopScene`, `ShopHelActionScene`, `ShopHelFightScene`, and `ShopItemBoxExtScene`).
6. Missing files return an explicit unresolved-resource result; they are not substituted with APK assets, palette variants, or guessed coordinates.
7. The loader must be testable outside the signed APK before any implementation authorization.

### Suggested record shape

```text
ResourceRecord {
  category: footer | shop
  basename: exact filename
  source_folder: Drive folder ID
  drive_file_id: Drive file ID
  size_bytes: integer
  sha256: lowercase hex
  native_callers: bounded caller family
  apk_match: drive_only_no_exact_apk_member
}
```

## ShopTop recovery status

| Area | Native evidence | Recovery status | Safe next action |
|---|---|---|---|
| ShopTop button atlas/base | `ShopTopScene::setLayoutControl()` resource family | No exact standalone Drive member recovered | Search Drive by exact native basenames and archive metadata only |
| ShopTop layout | `layout_shop_topV2.csv` | Missing complete bytes | Recover original CSV; do not infer geometry |
| Shop extension layouts | `layout_shop_ext_top.csv`, `layout_shop_hel_action.csv`, `layout_shop_hel_fight.csv`, `layout_shop_item_box_ext.csv`, `layout_shop_unit_box_ext.csv` | Missing complete bytes | Recover original CSVs before scene reconstruction |
| Footer campaign layouts | `layout_footerRaid.csv`, `layout_footerCampaing.csv` | Missing complete bytes | Keep as evidence gaps |
| External PNGs | 12 D15 shop entries | Three-folder duplicate inventory, hash-consistent | Use only through the bounded external-pack contract |

## Provenance and safeguards

Primary shop folder: `1C7CPza7QNU87gM-uGLq-FyFIV55iLhCC`. Duplicate folders: `1_GKIDRLkgmbgBToMLggsD5d5xK42kj6R` and `1ooYXA1RXCHj8SQpRVKce3Q7SQjBdb3iM`. The D15 source folder and hashes remain unchanged.

No APK, native library, build output, save, signer, package identity, or existing audit was changed. This report defines a testable boundary only; it does not authorize injection, rebuilding, signing, installation, or release.
