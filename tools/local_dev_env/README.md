# Brave Frontier Offline Native — Permanent Local Windows + WSL2 Dev & APK Build Environment

Dedicated Windows workspace: `E:\BraveFrontierDevelopment`

This directory contains the repeatable setup and one-click build pipeline for the native ARM64 Android application (`org.bravefrontier.offlinenative`), reusing the exact GitHub CI toolchain and existing native conversion build scripts without duplicating or reconstructing the game.

## Exact Pinned Toolchain Versions (from `.github/workflows/cv113-radio-fullskip.yml`)

- **WSL2 Linux**: Ubuntu 24.04 LTS
- **Android Command-Line Tools**: `15859902` (`commandlinetools-linux-15859902_latest.zip`)
- **Android Platform**: `platforms;android-35`
- **Android Build Tools**: `build-tools;35.0.0` (`aapt2`, `d8`, `zipalign`, `apksigner`)
- **Android NDK**: `ndk;29.0.14206865`
- **JDK**: OpenJDK 21 (with `--release 8` bytecode target for Android DEX compatibility)
- **Host C Compiler & Sanitizers**: `clang` + `libclang-rt-18-dev` (ASan/UBSan)
- **Build & Tooling**: Python 3.12, Git, CMake, Ninja, `gh` (GitHub CLI), `curl`, `unzip`

## Workspace Layout (`E:\BraveFrontierDevelopment`)

```text
E:\BraveFrontierDevelopment\
├── repo\                       # Public git checkout (HmoobGod/Brave-Frontier-Offline-Public)
├── private\                    # NEVER committed to GitHub
│   ├── signing\                # Permanent owner signing key (BF_native_signing.p12 + BF_native_signing_recovery.txt)
│   ├── assets\                 # Private CV107-R1 supplement (recovered.tsv + recovered.zip)
│   └── retained\               # Cached public cv14.zip bridge artifact
├── sdk\                        # Android SDK + NDK 29.0.14206865 (installed in WSL2 or mirrored)
├── build\                      # Ephemeral build intermediates
├── out\                        # Final signed lightweight APKs + delivery receipts
└── Build-BF-APK.bat            # One-click Windows build & sign launcher
```

## First-Time Setup (Windows PowerShell)

1. Open **PowerShell** on Windows and run:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\Setup-BF-DevEnv.ps1
   ```
2. Place your private signing files (from your private Google Drive CV106 handoff) into:
   - `E:\BraveFrontierDevelopment\private\signing\BF_native_signing.p12`
   - `E:\BraveFrontierDevelopment\private\signing\BF_native_signing_recovery.txt`
3. (Required) Place your verified private `CV107-R1` asset supplement (`recovered.tsv` and `recovered.zip`) into:
   - `E:\BraveFrontierDevelopment\private\assets\recovered.tsv`
   - `E:\BraveFrontierDevelopment\private\assets\recovered.zip`
   The builder refuses signed delivery unless the accepted 102-member resource supplement matches its pinned SHA-256. New asset supplements require an explicit verified pin update.

## One-Click Builds for Future Updates

Refresh the workspace launcher from this branch (the setup script copies it to the workspace root), then double-click it or run from PowerShell/cmd:

```cmd
E:\BraveFrontierDevelopment\Build-BF-APK.bat 115001 CV115
```

- Compiles and runs inherited host suites plus CV114 progression/Auto Battle and CV115 energy tests.
- Compiles the ARM64 native engine (`arm64-v8a`) and DEX via `build.sh`.
- Attaches the verified private `CV107-R1` supplement (`ZIP_STORED`), aligns with `zipalign -f -p 4`, and signs (APK Signature Scheme v3) with your permanent owner key.
- Verifies `zipalign -c -p 4`, `apksigner verify --verbose --print-certs`, `aapt2` manifest/permissions (no `INTERNET` permission), and ZIP/payload integrity.
- Writes the signed APK and delivery receipt JSON into `E:\BraveFrontierDevelopment\out\`.
