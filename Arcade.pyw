"""Launch the prebuilt GPUI exhibition without a terminal or browser."""
import ctypes
import os
from pathlib import Path
import subprocess
import sys

folder=Path(__file__).resolve().parent
exe=Path(os.environ["LOCALAPPDATA"])/"OrbitDrop/target/debug/race.exe"
try:
    if not exe.is_file():
        raise RuntimeError("Run Arcade.cmd once to build the native renderer.")
    subprocess.run([sys.executable,str(folder/"native_game.py"),"--demo"],cwd=folder,check=True)
except Exception as exc:
    ctypes.windll.user32.MessageBoxW(0,str(exc),"Orbit Drop",16)
