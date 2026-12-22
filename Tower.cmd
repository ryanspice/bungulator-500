@echo off
cd /d "%~dp0"
set "CARGO_TARGET_DIR=%LOCALAPPDATA%\OrbitDrop\target"
cargo run --locked --manifest-path native\Cargo.toml -j 6
if errorlevel 1 pause
