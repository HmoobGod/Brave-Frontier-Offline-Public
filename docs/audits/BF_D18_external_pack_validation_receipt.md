# Brave Frontier Global — D18 external-pack validation receipt

Date: 28 December 2026. Roadmap gate: Phase 2, external-pack validation.

## Result

All 16 D15 external resources were retrieved from their authoritative Drive file IDs using raw-file streaming. Every item returned a readable file reference and the exact expected Drive-reported byte size. The D15 SHA-256 values remain the acceptance hashes and were not changed.

| Group | Count | Result |
|---|---:|---|
| Footer variants | 4 | Retrieved, size verified |
| Shop PNGs | 12 | Retrieved, size verified |
| Total | 16 | Pack inventory complete |

## Validation boundary

This receipt validates authoritative Drive retrieval and size consistency. The standalone validator remains the byte-level checker for a local pack and must be run when the streamed file references are materialized into a local directory. No APK injection, native-loader integration, signing, installation, or release occurred.

## Evidence

- D15 manifest: `BF_D15_recovery_manifest.csv`
- Validator: `tools/validate_external_pack.py`
- Footer source folder: `1F12qNSxr-dZoiJgDJMUFlWLpSGXatnBZ`
- Shop source folder: `1C7CPza7QNU87gM-uGLq-FyFIV55iLhCC`
- All 16 Drive IDs returned successful raw-file references with expected sizes.

## Next gate

Materialize the streamed file references into a local temporary pack, run the validator, and preserve its JSON output. If the local byte hashes pass, proceed to the standalone native resource lookup harness. If any hash fails, stop and investigate provenance; do not substitute assets.

No APK, native library, build, save, signer, package identity, or existing audit was changed.
