"""Build a portable copy of Luma using the current Python environment."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile",
        "--windowed", "--noupx", "--name=Luma", "--icon=assets/luma.ico",
        "--add-data=luma/chevron.svg:luma", "--collect-data=tzdata",
        "--exclude-module=PyQt5", "--exclude-module=PyQt6",
        "--exclude-module=numpy", "--exclude-module=matplotlib",
        "--exclude-module=tkinter", "--exclude-module=IPython",
        "--log-level=WARN", "main.py",
    ], cwd=root, check=True)
