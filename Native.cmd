@echo off
setlocal
cd /d "%~dp0"
set "CARGO_TARGET_DIR=%LOCALAPPDATA%\OrbitDrop\target"
cargo build --locked --manifest-path native\Cargo.toml --bin race -j 6
if errorlevel 1 goto failed
python native_game.py %*
if not errorlevel 1 exit /b 0
:failed
pause
exit /b 1
