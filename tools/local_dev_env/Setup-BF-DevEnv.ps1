<#
.SYNOPSIS
    One-time setup for the permanent local Brave Frontier Offline Android dev & APK build environment.
    Workspace: E:\BraveFrontierDevelopment (Windows host + WSL2 Ubuntu-24.04 toolchain).
#>
[CmdletBinding()]
param(
    [string]$Workspace = "E:\BraveFrontierDevelopment",
    [string]$WslDistro = "Ubuntu-24.04",
    [string]$Branch = "local-dev-env-cv113",
    [string]$RepoUrl = "https://github.com/HmoobGod/Brave-Frontier-Offline-Public.git"
)

$ErrorActionPreference = "Stop"

Write-Host "=== Brave Frontier Offline Native: Permanent Dev Environment Setup ===" -ForegroundColor Cyan
Write-Host "Workspace: $Workspace"
Write-Host "WSL Distro: $WslDistro"

# 1. Create dedicated workspace directory tree (keeping private assets & signing outside repo)
$dirs = @(
    $Workspace,
    (Join-Path $Workspace "private"),
    (Join-Path $Workspace "private\signing"),
    (Join-Path $Workspace "private\assets"),
    (Join-Path $Workspace "private\retained"),
    (Join-Path $Workspace "build"),
    (Join-Path $Workspace "out")
)
foreach ($d in $dirs) {
    if (-not (Test-Path $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
        Write-Host "Created $d"
    }
}

# 2. Ensure Git & GitHub CLI are available on Windows (via winget if missing)
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Git for Windows via winget..." -ForegroundColor Yellow
    winget install --id Git.Git -e --source winget --accept-package-agreements --accept-source-agreements
}
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
    Write-Host "Installing GitHub CLI via winget..." -ForegroundColor Yellow
    winget install --id GitHub.cli -e --source winget --accept-package-agreements --accept-source-agreements
}

# 3. Clone or update public repository into E:\BraveFrontierDevelopment\repo
$repoDir = Join-Path $Workspace "repo"
if (-not (Test-Path (Join-Path $repoDir ".git"))) {
    Write-Host "Cloning $RepoUrl into $repoDir ..." -ForegroundColor Cyan
    git clone --branch $Branch $RepoUrl $repoDir
} else {
    Write-Host "Updating existing repository in $repoDir ..." -ForegroundColor Cyan
    git -C $repoDir fetch origin
}

# Copy one-click launcher to workspace root
$launcherSrc = Join-Path $repoDir "tools\local_dev_env\Build-BF-APK.bat"
$launcherDst = Join-Path $Workspace "Build-BF-APK.bat"
if (Test-Path $launcherSrc) {
    Copy-Item $launcherSrc $launcherDst -Force
    Write-Host "Installed one-click launcher: $launcherDst" -ForegroundColor Green
}

# 4. Ensure WSL2 Ubuntu-24.04 is installed
$wslList = (& wsl.exe -l -q 2>$null) -replace "`0", "" | ForEach-Object { $_.Trim() }
if ($wslList -notcontains $WslDistro) {
    Write-Host "WSL distro '$WslDistro' not found. Installing via 'wsl --install -d $WslDistro'..." -ForegroundColor Yellow
    wsl.exe --install -d $WslDistro
    Write-Host "If WSL requested a reboot or initial Linux username setup, complete that and re-run Setup-BF-DevEnv.ps1." -ForegroundColor Yellow
    exit 0
}

# 5. Bootstrap exact CI-pinned Linux + Android SDK/NDK/JDK/Clang/CMake/Ninja toolchain inside WSL2
Write-Host "Installing pinned Android SDK/NDK/JDK/Clang/Python/CMake/Ninja toolchain inside WSL2 ($WslDistro)..." -ForegroundColor Cyan

$wslBootstrap = @'
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

sudo apt-get update -qq
sudo apt-get install -y -qq \
  openjdk-21-jdk \
  clang \
  libclang-rt-18-dev \
  cmake \
  ninja-build \
  python3 \
  python3-pip \
  git \
  curl \
  unzip \
  zip \
  ca-certificates \
  gh

export ANDROID_HOME="$HOME/android-sdk"
mkdir -p "$ANDROID_HOME/cmdline-tools"

if [ ! -x "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" ]; then
  TMP_CLI="$(mktemp -d)"
  curl --fail --location --retry 2 \
    "https://dl.google.com/android/repository/commandlinetools-linux-15859902_latest.zip" \
    -o "$TMP_CLI/cli.zip"
  echo "4e4c464f145a7512b57d088ac6c278c03c9eea610886b35a5e0804e74eedf583  $TMP_CLI/cli.zip" | sha256sum -c -
  unzip -q "$TMP_CLI/cli.zip" -d "$ANDROID_HOME/cmdline-tools"
  rm -rf "$ANDROID_HOME/cmdline-tools/latest"
  mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest"
  rm -rf "$TMP_CLI"
fi

export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/build-tools/35.0.0:$PATH"
set +o pipefail
yes | sdkmanager --sdk_root="$ANDROID_HOME" --licenses >/dev/null || true
set -o pipefail
sdkmanager --sdk_root="$ANDROID_HOME" --install \
  "platforms;android-35" \
  "build-tools;35.0.0" \
  "ndk;29.0.14206865" \
  "platform-tools"

# Persist ANDROID_HOME in ~/.bashrc if not already present
if ! grep -q 'ANDROID_HOME=' "$HOME/.bashrc" 2>/dev/null; then
  cat >> "$HOME/.bashrc" <<'RC'
export ANDROID_HOME="$HOME/android-sdk"
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/build-tools/35.0.0:$ANDROID_HOME/platform-tools:$PATH"
RC
fi

echo "=== Toolchain Verification ==="
java -version
clang --version | head -n 1
python3 --version
cmake --version | head -n 1
ninja --version
ls -d "$ANDROID_HOME/platforms/android-35" "$ANDROID_HOME/build-tools/35.0.0" "$ANDROID_HOME/ndk/29.0.14206865"
echo "WSL2 toolchain ready."
'@

$wslBootstrapUnix = $wslBootstrap -replace "`r`n", "`n"
$wslBootstrapUnix | wsl.exe -d $WslDistro -- bash -s

Write-Host ""
Write-Host "=== Setup Complete ===" -ForegroundColor Green
Write-Host "Next steps (private files kept OUTSIDE the public repo):"
Write-Host "  1. Copy BF_native_signing.p12 and BF_native_signing_recovery.txt into:"
Write-Host "       $Workspace\private\signing\"
Write-Host "  2. Copy verified recovered.tsv and recovered.zip into:"
Write-Host "       $Workspace\private\assets\"
Write-Host "  3. Double-click $Workspace\Build-BF-APK.bat to build, test, align, sign, and verify your APK."
