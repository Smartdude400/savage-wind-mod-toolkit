@echo off
rem Builds the window (needs Rust) and puts it in place as modkit\studio\Mod Studio.exe. Close Mod Studio first.
cd /d "%~dp0"
cargo test --release --offline -q || cargo test --release -q || exit /b 1
cargo build --release --offline || cargo build --release || exit /b 1
copy /y target\release\mod-studio.exe "..\Mod Studio.exe" >nul || (echo Mod Studio is still open: close it and try again. & exit /b 1)
echo done
