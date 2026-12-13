@echo off
setlocal
where cmake >nul 2>nul || (echo ERROR: CMake 3.24+ not found.& exit /b 1)
where ffmpeg >nul 2>nul || (echo ERROR: ffmpeg not found on PATH.& exit /b 1)
where ffprobe >nul 2>nul || (echo ERROR: ffprobe not found on PATH.& exit /b 1)
echo === Tool versions ===
cmake --version
ffmpeg -version | findstr /B /C:"ffmpeg version"
ffprobe -version | findstr /B /C:"ffprobe version"
where cl >nul 2>nul && (echo MSVC compiler: & cl 2>&1 | findstr /C:"Version") || echo MSVC cl.exe not found in this shell.
where clang++ >nul 2>nul && clang++ --version
echo.
echo === Configure ===
cmake -S . -B build -A x64
if errorlevel 1 exit /b 1
echo === Build ===
cmake --build build --config Release
if errorlevel 1 exit /b 1
echo === Environment check complete ===
