# CV74 private bulk packaging

The signed CV73.1 source shell can carry the full 115-entry private payload as one classic ZIP APK using unsigned 32-bit offsets. This is an experimental alternative to split APKs. `large_classic.py` scopes the Python writer threshold change and verifies that no ZIP64 records are required. `verify_full.py` rechecks every non-directory shell member and every stored payload against the pinned plan. `signed_recipe.py` preserves the exact signed binary as a private skeleton and validated original payload references; it neither signs nor modifies original archives. Verify both the reconstructed APK SHA and Android signature before use.

`LargeAssetProbe.java`, `ProbeManifest.xml` and `synthetic_large.py` implement an independent public-data-only Android runtime test of a roughly 2.91 GB APK. A successful run proves ordinary installation and AssetManager reads across the 2 GiB offset boundary on that emulator, not original game functionality or owner-device installation. A failed or cancelled run is not a runtime pass. Never put private payloads or signing keys into public CI.

The CV73.1 Android resource reader and catalog IDs are unchanged. Persistent account reopening, authentic Home, first playable native battle and eleven unmatched path hashes still need validation. Do not deliver intermediate APKs to the owner.
