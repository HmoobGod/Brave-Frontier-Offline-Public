set(ANDROID_ABI arm64-v8a CACHE STRING "")
set(ANDROID_PLATFORM android-30 CACHE STRING "")
set(ANDROID_STL c++_shared CACHE STRING "")
include("$ENV{VCPKG_ROOT}/scripts/toolchains/android.cmake")
