# Brave Frontier — D28 signature provenance status

28 December 2026. Read-only archival integrity check, following D27 commit `1693b891f94bdad3927d885df8a2bc16478e946a`.

- D1/D27 archive digest reverified; 2,048 unique ZIP entries with clean CRC checks.
- Standard APK v2 RSA/SHA-256 signature, certificate/public-key consistency, and 66-chunk protected-content digest independently verified.
- V1 detached CMS signature, signed manifest digest, and all 2,045 named entry digests verified. Zero unsigned non-signature members.
- V1 and v2 signer fingerprints agree with each other and the historical publisher-certificate record. The separate whole-file edition digest remains different; cause undetermined.
- Bounded verification only: additional signature algorithm and other signing-block entries were not fully validated; no Android platform acceptance test. Detailed provenance and fingerprints remain in the private Drive report.

No APK, source, signer, build, save, installation, or release changes. No proprietary bytes or private fingerprints published.
