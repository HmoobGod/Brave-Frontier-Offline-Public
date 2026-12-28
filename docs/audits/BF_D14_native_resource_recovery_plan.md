# Brave Frontier Global — D14 native resource recovery plan

Date: 28 December 2026. Read-only continuation of D13. No build or project state was changed.

## Recovery priorities

### Priority 0 — Keep APK-authoritative assets unchanged

Seven footer assets are exact APK matches, including `footer_base.plist`, `footer_base2.png`, `footer_btn.plist`, `footer_btn.png`, `footer_btn2.png`, and both campaign footer files. They require no recovery. The APK bytes remain authoritative.

`footer_base.png` is a palette/RGB revision. The Drive copy has the same geometry and transparency but a 30-color palette, while the APK uses a 256-entry palette and `sBIT` metadata. It must remain explicitly edition-labeled and must not silently replace the APK member.

### Priority 1 — Recover Drive-only footer variants

These are complete, hash-verified files with no APK member by basename:

- `footer_btn2_home.png`
- `footer_btn2_summoner_woman.png`
- `footer_btn3.png`
- `footer_btn_summoner_home.png`

They are the first recovery candidates because the native footer code references the surrounding footer families and these files are already available in duplicate, hash-consistent Drive folders. Recovery should preserve their original names, hashes and provenance.

### Priority 2 — Recover the 12 external shop PNGs

All 12 are complete and hash-consistent across three `shop_top` folders:

- Buy bundle and coin assets
- Friend box extension assets
- Helper action and fight assets
- Item box extension assets

Their native callers are `ShopExtTopScene`, `ShopHelActionScene`, `ShopHelFightScene`, `ShopItemBoxExtScene` and related Shop update paths. They are suitable for an exact external resource pack after path and edition checks. The two unit-box files are already exact APK members.

### Priority 3 — Search for ShopTop button art

Native `ShopTopScene::setLayoutControl()` references `shop_top_btn_base.png`, gem, unit, item, friend, buy-item and stamp button resources. Exact-name Drive search found no recoverable standalone files. These remain research targets. No substitute should be fabricated from similarly named assets.

### Priority 4 — Recover missing layout CSV files

The following native-referenced layouts remain unavailable as complete bytes:

- `layout_shop_topV2.csv`
- `layout_shop_ext_top.csv`
- `layout_shop_hel_action.csv`
- `layout_shop_hel_fight.csv`
- `layout_shop_item_box_ext.csv`
- `layout_shop_unit_box_ext.csv`
- `layout_footerRaid.csv`
- `layout_footerCampaing.csv`

These files control layout geometry and should be recovered before any authenticity-sensitive scene reconstruction. Their absence is a hard evidence gap, not permission to infer coordinates from a different edition.

## Edition-safe recovery rules

1. Preserve the verified APK member whenever an exact APK copy exists.
2. Keep Drive-only files in a separate provenance-labeled external pack.
3. Keep `footer_base.png` Drive and APK editions separate because their bytes and palette precision differ.
4. Record source folder, file name, byte size and SHA-256 for every recovered file.
5. Do not merge, rebuild, sign, install or alter saves during this planning pass.

## Current blockers

Drive provides the external PNG bytes but not the missing ShopTop button art or the listed CSV layout files. The native library proves those resource names are expected. It does not prove where the missing bytes were hosted at runtime.

## Next read-only action

Prepare a manifest-only recovery packet for Priority 1 and Priority 2 containing original Drive file IDs, hashes, sizes, native caller names and APK-match status. Do not write those assets into an APK or build until a separate implementation request authorizes it.

