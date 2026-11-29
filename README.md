# Native conversion compilation lane — CV05

Dedicated compile-only branch. Do not merge this branch into main or open a PR to the reconstruction; its tree deliberately excludes the existing APK workflows. The main branch, PR647, signed APKs, saves and assets are unchanged.

Source-only candidate archive: CV04 Android embedded server adapter, ten code files, SHA256 c5449ee9308a93dad02c682258a729290f73734b4fe2c50de5d26cc225ea5618. Unzip to inspect the complete candidate source. prepare.py checks exact upstream Git blob identities before transforming the source tree. No owner APK, original game assets, private data, credentials or signing keys included.

Build references: Revived server f9d0b5a324ecb517e257d8d0c39413840caa851b (AGPL-3.0-or-later; vendored packet-generator MPL-2.0, preserve upstream notices), vcpkg efa4634bd526b87559684607d2cbbdeeec0f07d8, Drogon v1.9.12 commit 89aca8c7993c8194f2c109c1d06a3b45bf363d5d. The source candidate is intended as a modification to the AGPL server, not a relicensing of other project branches. Upstream source and third-party licenses are retrieved at build time. Do not distribute an APK or compiled backend until applicable licensing and distribution obligations are satisfied.

First target: independent Linux standalone compile and Android arm64-v8a embedded offlinemod compile/link, not a runtime test or playable APK. Record exact tools, errors, and outputs; retain dependency caches. No production requests, no signing, no deployment, no schedules. A successful compile does not prove native startup, request routing, or gameplay.
