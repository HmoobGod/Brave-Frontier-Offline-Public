# Brave Frontier Global — D15 recovery manifest

Date: 28 December 2026. Read-only continuation from D14 commit `24e9059f0f352a478e69b080044eb658d29429a0`.

All entries below are provenance records only. They are not APK replacements. Every listed asset is Drive-only by exact basename: no matching member was found in the verified APK. Footer callers are the native footer family; shop callers are scene-family mappings from the native resource audit.

## Provenance

- Footer source folder: `1F12qNSxr-dZoiJgDJMUFlWLpSGXatnBZ`; duplicate rich-footer folders were byte/hash-consistent.
- Shop source folder: `1C7CPza7QNU87gM-uGLq-FyFIV55iLhCC`; duplicate `shop_top` folders were byte/hash-consistent.
- APK baseline SHA-256: `346d29478b3a2a8246c79267abf7c5d9e1e785b10d63677dbdf93fb14d139bf9`.

## Recovery manifest

| Category | Filename | Drive file ID | Size | SHA-256 | Native callers | APK-match status |
|---|---|---|---:|---|---|---|
| footer | footer_btn2_home.png | 1Rm_idSpZHr3INAuNJaRyRg_PxndeXWOK | 10587 | 22ed0eae20ba7f4d22b1bde62408f8d031a987f993eecdb0ab62222d73bbea76 | GameScene::setFooter(int); GameScene::updateFooter() | Drive-only; no APK member by exact basename |
| footer | footer_btn2_summoner_woman.png | 1pa6QJ-nq6Ol_N_qTCyBHDdXGk2i1m9C3 | 11137 | 93605e21e74f22e008e6461683c4ec270f127ed5b061b6cdb501e26942ff3e37 | GameScene::setFooter(int); GameScene::updateFooter() | Drive-only; no APK member by exact basename |
| footer | footer_btn3.png | 1q9sUWJvp8dq53Ev3cS6QixrwgO0L8Qb7 | 112385 | 3966943b7b984d65fd8aab2635a35d24498b9abc04cc92cb9d26835b31df092b | GameScene::setFooter(int); GameScene::updateFooter() | Drive-only; no APK member by exact basename |
| footer | footer_btn_summoner_home.png | 12D-M-4cwcvJqzjiqp84XdLkbdv6Vr2lf | 9835 | b203b3c9dea0f9370fb0560eabbc495b6189d28cea0e7e17fbbd8dd168a39b44 | GameScene::setFooter(int); GameScene::updateFooter() | Drive-only; no APK member by exact basename |
| shop | buy_bundle1.png | 1ZCsK3iypdeBsaetpC_-idLoNefHNk2rW | 7512 | d4e057a8c059f60d5216d19ebef1512a79070a0d044c056c48ac2bf7fab2c257 | BundlePurchaseScene::initialize(); TargetedBundleScene::setMainWindow() | Drive-only; no APK member by exact basename |
| shop | buy_bundle2.png | 1MVSqk3TcD7S1K91NfTy6GXPZBfW9foSk | 6900 | b08e09396210d19a7a11215eac8e92b244e6222072488bf927cd82a35e6ab349 | BundlePurchaseScene::initialize(); TargetedBundleScene::setMainWindow() | Drive-only; no APK member by exact basename |
| shop | buy_coin1.png | 1GE04zF6wyxkPJCzjPztjUU34n1BenRd4 | 8751 | ebbbd32d98dd209e8253c4d3411527b7c322c8ca9d72c40ea2bf34b66ab50e12 | ShopBuyCoinScene::initialize(); ShopBuyCoinScene::setCoinList() | Drive-only; no APK member by exact basename |
| shop | buy_coin2.png | 1c84aZnFqUDJ7XKYxknrVjmTjsA8qeGlW | 8449 | 60503e31b2becbd82ef5de0743c589e6d2ad8e948756fedcf51d0a4f60736a36 | ShopBuyCoinScene::initialize(); ShopBuyCoinScene::setCoinList() | Drive-only; no APK member by exact basename |
| shop | friend_box_ext1.png | 1XFwf5oTIG9CoPZS9Vm_CMJVlV7CZm6F6 | 9147 | 6f3d2e74656b61d741420b58b58137e0fac1037535ada32fe64c815026541dde | ShopExtTopScene::setLayoutControl(); ShopFriendExtScene | Drive-only; no APK member by exact basename |
| shop | friend_box_ext2.png | 1pDRwdXebU-Vllv62ca-4KXI7H7s_kdSJ | 8521 | 969565e341fe1538e7a673aafb06e0356c0cd29352f26620ad4230171a501989 | ShopExtTopScene::setLayoutControl(); ShopFriendExtScene | Drive-only; no APK member by exact basename |
| shop | hel_action1.png | 1WilEE-_xMDZsjMInk1KTUz8fMov9fAAU | 8776 | e07608d1c9c80dea6a49953a7ffcd3a7a00ce3f92dd2d5ff5bea7d2c99cd2e2c | ShopHelActionScene::setLayoutControl(); ShopHelFightScene::setLayoutControl() | Drive-only; no APK member by exact basename |
| shop | hel_action2.png | 1eFCQTV2-PkmSJx3YG9UOHEWCKMbcTvpC | 8476 | 6c2227c07a77fa068f30af579a60620adf851ebabad08e1c38e3c415d4ae5c92 | ShopHelActionScene::setLayoutControl(); ShopHelFightScene::setLayoutControl() | Drive-only; no APK member by exact basename |
| shop | hel_fight1.png | 1ahkNtQfaY0sE2V3JwqdzwTWhf43IBJRr | 10913 | a86a29279a84844d132de38c6221e37e10d9feb5a40c35d61d6099f4e185506a | ShopHelFightScene::setLayoutControl() | Drive-only; no APK member by exact basename |
| shop | hel_fight2.png | 1lJLS_lId9k1N_c-4yLPKQhkdBFPk_BLZ | 10552 | 53b492d2a9f245959ca9870d85204431bb115d5cbac391e132615a0b9ce3d0f9 | ShopHelFightScene::setLayoutControl() | Drive-only; no APK member by exact basename |
| shop | item_box_ext1.png | 1mmSzOH8jEncEgm9GLzfO-0cG53pT6zSE | 11214 | 1075c3887ecd245427a0f2b3db3d5b9ff0f02c98f05df275b305bb3dd9b4e131 | ShopExtTopScene::setLayoutControl(); ShopItemBoxExtScene | Drive-only; no APK member by exact basename |
| shop | item_box_ext2.png | 1zC2xZiTJYONCxnU400t5pwIbi6aKqTgN | 10963 | 2c0c8ddbacd747010028ec5613a735e338a2f7f57b9c95bc8da363f412b5ded8 | ShopExtTopScene::setLayoutControl(); ShopItemBoxExtScene | Drive-only; no APK member by exact basename |

## Safety disposition

No APK, build, save, signer, or existing audit was changed. These files remain separate external recovery candidates. `footer_base.png` edition differences and missing layout CSVs remain explicit blockers; no substitute assets or inferred coordinates are authorized.
