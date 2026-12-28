# Brave Frontier Global — D12 footer edition comparison

Date: 28 December 2026. Read-only continuation of D11. No project, APK or build state was changed.

## Compared files

| Source | Size | SHA-256 |
|---|---:|---|
| Drive footer archive `footer_base.png` | 42,182 bytes | `99a7c18966f3dc5787d90a01caf89ccb19113298c6a2f2a433bdcce0f15d9295` |
| APK `assets/footer_base.png` | 69,545 bytes | `78294b3bbbfa1b74e29045cb3e033db7f8f092e05849ea86d1f288c601391d30` |

## PNG structure

Both files decode as paletted PNGs at exactly 256 × 1024 pixels with binary transparency. The Drive file has chunks `IHDR`, `PLTE` with 30 palette entries, `tRNS`, `IDAT`, and `IEND`. The APK file has `IHDR`, an additional `sBIT` chunk, `PLTE` with 256 entries, `tRNS`, `IDAT`, and `IEND`.

## Pixel-level comparison

- Alpha masks are exactly identical across all 262,144 pixels.
- The transparent and occupied geometry therefore matches exactly.
- 85,276 pixels have different RGB values after decoding to RGBA.
- Differences are confined to rows 2 through 641. Rows 642 through 1023 are identical.
- Maximum per-channel RGB difference is 13.
- Mean absolute RGB difference across the full image is approximately R 0.351, G 0.280, B 0.315.
- The Drive decode has 30 rendered RGB colors. The APK decode has 254 rendered RGB colors.

## Edition conclusion

This is the same footer geometry and transparency mask rendered with different palette precision. The Drive copy is a lower-color quantized edition. The APK copy is a higher-color edition with an `sBIT` metadata chunk and a much richer palette. The evidence supports a palette/encoding revision, not a different sprite layout or changed transparent regions.

The Drive copy is suitable as an exact archive asset with known provenance. It should not silently replace the APK member in an authenticity-sensitive build because its bytes and color palette differ. The APK member remains the authoritative byte source for the verified Global APK.

## Preservation

No archive file was inserted into any build. Existing builds, APKs, saves, package identity, signer and safeguards remain untouched.

