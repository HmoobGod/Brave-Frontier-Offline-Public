# Brave Frontier Global — D13 footer asset authenticity audit

Date: 28 December 2026. Read-only continuation of D12. No APK, build or project state was changed.

## Classification summary

The 12 footer archive assets were compared against every APK ZIP member by exact basename, SHA-256 and decoded image content where applicable.

- Exact APK matches: 7
- Palette/RGB revision: 1
- Drive-only variants: 4
- Unchecked or missing archive files: 0

## Complete matrix

| Asset | Drive SHA-256 | Classification | APK SHA-256 / notes |
|---|---|---|---|
| `footer_base.plist` | `26d48b2a258a5b331a0724a9b7590e598613c11aac130d17c61ff6a8b94ca1cc` | Exact APK match | Same hash |
| `footer_base.png` | `99a7c18966f3dc5787d90a01caf89ccb19113298c6a2f2a433bdcce0f15d9295` | Palette/RGB revision | APK `78294b3bbbfa1b74e29045cb3e033db7f8f092e05849ea86d1f288c601391d30`. Same 256×1024 geometry and alpha mask, 85,276 RGB pixels differ |
| `footer_base2.png` | `d2020b2f3ba69ec60d6571c1c013444dc62a098d42c84cf6a72032805e57aa40` | Exact APK match | Same hash, zero decoded pixel differences |
| `footer_btn.plist` | `524775f93c135ddebc2364ec0a4b04ff694b800a496a9ce143f1fea3a42546af` | Exact APK match | Same hash |
| `footer_btn.png` | `8b333985e343ee968579f0859afd43fafeff633d9dc1bdeb56fd6f24a813d1ce` | Exact APK match | Same hash, 512×872, zero decoded pixel differences |
| `footer_btn2.png` | `f578d9b2ab2d7167832002cdd04376000cec1f6f91d6c5d878e9fbfa7875a61b` | Exact APK match | Same hash, 512×1024, zero decoded pixel differences |
| `footer_btn2_home.png` | `22ed0eae20ba7f4d22b1bde62408f8d031a987f993eecdb0ab62222d73bbea76` | Drive-only variant | No APK member by basename |
| `footer_btn2_summoner_woman.png` | `93605e21e74f22e008e6461683c4ec270f127ed5b061b6cdb501e26942ff3e37` | Drive-only variant | No APK member by basename |
| `footer_btn3.png` | `3966943b7b984d65fd8aab2635a35d24498b9abc04cc92cb9d26835b31df092b` | Drive-only variant | No APK member by basename |
| `footer_btn_campaing.plist` | `82f26649893ff0dfb846ce997d1db1ce438717dc194f045b8860bfee35ca82cb` | Exact APK match | Same hash |
| `footer_btn_campaing.png` | `1c665c3e85a78db0fb514a332b89a9fad94d38c8f609ea3db757d4d44fa91937` | Exact APK match | Same hash, 512×512, zero decoded pixel differences |
| `footer_btn_summoner_home.png` | `b203b3c9dea0f9370fb0560eabbc495b6189d28cea0e7e17fbbd8dd168a39b44` | Drive-only variant | No APK member by basename |

## Authenticity conclusion

Seven Drive footer files are byte-identical to the verified Global APK members. `footer_base.png` is the only shared-name revision. Its geometry and transparency match, while its Drive palette is quantized to 30 colors and the APK uses a 256-entry palette with `sBIT` metadata. Four footer variants are complete, hash-verified Drive assets with no corresponding APK member.

For an authenticity-preserving build, the APK bytes should remain authoritative for the seven exact matches and for the APK edition of `footer_base.png`. The four Drive-only variants can be treated as external archive assets with explicit provenance.

## Preservation

No archive file was inserted into any build. Existing builds, APKs, saves, package identity, signer and safeguards remain untouched.

