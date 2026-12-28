# Brave Frontier — D27 archive identity recovery

Date: 28 December 2026. Read-only file recovery from D1 provenance, following the D26 input-access blocker.

## Verified results

- The original D1 Drive file ID still resolves to `sg.gumi.bravefrontier-2.19.6.0.11014182.apk`. The private ID is recorded in the D1 Drive report, not repeated in the public repository.
- Drive metadata reports 66,432,378 bytes and SHA-256 `346d29478b3a2a8246c79267abf7c5d9e1e785b10d63677dbdf93fb14d139bf9`.
- Independently downloaded archive bytes match that exact D1 APK digest.
- The ZIP member `lib/arm64-v8a/libgame.so` is 42,564,848 bytes. Its independently computed SHA-256 is `076c8ed12e84d122938255c1530a4d4b1853d876b5928dd0c2389538fc4cad95`, matching D1 exactly.
- ELF magic, 64-bit class, and AArch64 machine identifier (183) verified.

## Scope and limitations

The D1 GitHub commit `1cb610674e7586409196b1697ecd690f35f520e6` contains only the read-only inventory tool. The original archive was recovered from Drive, not a GitHub build artifact. The historical APK digest discrepancy recorded in D1 remains open; this result establishes identity with the D1 research input, not original publisher-signature authenticity. No new disassembly, decompilation, game reconstruction, APK changes, execution, device installation, or build was performed. The original Drive file and all existing builds remain unchanged.

The D25/D26 binary-availability blocker is resolved for archive identity verification. Future provenance checks should use the pinned D1 file reference and both hashes, rather than relying on temporary workspace paths or filename search alone.
