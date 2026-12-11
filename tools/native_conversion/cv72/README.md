# CV72 bulk archive reader prototype

This source-only checkpoint adds an append-only random-access catalog and an exact, hash-checked ZIP member reader. It does not alter the CV71 Android runtime or change original APKs. The private archive, manifest, inventory, catalog data and test evidence stay outside this repository.

- `build_index.py` converts verified private TSVs and the pack manifest to the bounded binary format (big endian, 8-byte magic, prior count, append count, pack count, pack descriptors, offset table, sorted records).
- `BulkArchiveCatalog.java` validates the pinned index, preserves the existing 4,873 IDs, resolves exact paths using binary search, checks archive size/SHA on initial local acquisition and verifies each returned member's size and SHA independently.
- `BulkArchiveFixtureTest.java` tests a synthetic fixture, overlap/offset rejection, invalid lookup and corrupted pack/member handling.
- `BulkArchiveHostTest.java` tests every candidate ID and the real private archive sample. It requires the private checkpoint data and is not a public CI data dependency.

Host fixture: `javac -d classes *.java && java -cp classes org.bravefrontier.cv29activity.BulkArchiveFixtureTest`.

Android work remains: atomic private asset-pack staging (prefer lazy, per-pack), bounded concurrent resource handling, connect the existing exact URI admission policy and CV71 content lookup to this backend, validate signed private packaging size and Android runtime. No additional URI aliases or external fallback are introduced by this prototype. Do not treat the archive coverage or host checks as native gameplay proof.
