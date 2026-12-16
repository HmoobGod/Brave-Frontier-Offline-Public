@echo off
setlocal
REM One-click local Brave Frontier Offline Native APK build, test, align, sign, and verify launcher.
REM Usage:
REM   Build-BF-APK.bat [VERSION_CODE] [VERSION_NAME] [PREPARE_SCRIPT]
REM Example:
REM   Build-BF-APK.bat 113002 CV113.2 tools/native_conversion/cv113/prepare.py

set "WSL_DISTRO=Ubuntu-24.04"
set "WORKSPACE_WSL=/mnt/e/BraveFrontierDevelopment"
set "VER_CODE=%~1"
set "VER_NAME=%~2"
set "PREP_SCRIPT=%~3"

if "%VER_CODE%"=="" set "VER_CODE=113002"
if "%VER_NAME%"=="" set "VER_NAME=CV113.2"
if "%PREP_SCRIPT%"=="" set "PREP_SCRIPT=tools/native_conversion/cv113/prepare.py"

echo ============================================================================
echo  Brave Frontier Offline Native - One-Click Local APK Builder
echo  Workspace: E:\BraveFrontierDevelopment
echo  Version:   %VER_NAME% (versionCode=%VER_CODE%)
echo ============================================================================
echo.

wsl.exe -d "%WSL_DISTRO%" -- bash -lc "WORKSPACE='%WORKSPACE_WSL%' VERSION_CODE='%VER_CODE%' VERSION_NAME='%VER_NAME%' PREPARE_SCRIPT='%PREP_SCRIPT%' bash '%WORKSPACE_WSL%/repo/tools/local_dev_env/build_native_apk.sh'"
set "RC=%ERRORLEVEL%"

echo.
if not "%RC%"=="0" (
    echo [FAILED] Build exited with code %RC%.
    pause
    exit /b %RC%
)

echo [SUCCESS] Signed APK and verification receipt written to E:\BraveFrontierDevelopment\out\
pause
exit /b 0
