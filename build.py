"""Build a portable copy of Luna Calculator using the current Python environment."""
from pathlib import Path
import subprocess
import sys

from luna import __version__

APP_NAME = "Luna Calculator"


def windows_version_file(root):
    """Keep Explorer's version fields in sync with the app's release number."""
    from PyInstaller.utils.win32 import versioninfo as vi

    version = (*map(int, __version__.split(".")), 0)
    info = vi.VSVersionInfo(
        ffi=vi.FixedFileInfo(filevers=version, prodvers=version),
        kids=[
            vi.StringFileInfo([vi.StringTable("040904B0", [
                vi.StringStruct("FileDescription", APP_NAME),
                vi.StringStruct("FileVersion", __version__),
                vi.StringStruct("InternalName", APP_NAME),
                vi.StringStruct("OriginalFilename", f"{APP_NAME}.exe"),
                vi.StringStruct("ProductName", APP_NAME),
                vi.StringStruct("ProductVersion", __version__),
            ])]),
            vi.VarFileInfo([vi.VarStruct("Translation", [0x0409, 1200])]),
        ],
    )
    path = root / "build" / "version.txt"
    path.parent.mkdir(exist_ok=True)
    path.write_text(str(info), encoding="utf-8")
    return path


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    version_args = [f"--version-file={windows_version_file(root)}"] if sys.platform == "win32" else []
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--onefile",
        "--windowed", "--noupx", f"--name={APP_NAME}", "--icon=assets/luna.ico",
        *version_args,
        "--add-data=luna/chevron.svg:luna", "--collect-data=tzdata",
        "--exclude-module=PyQt5", "--exclude-module=PyQt6",
        "--exclude-module=numpy", "--exclude-module=matplotlib",
        "--exclude-module=tkinter", "--exclude-module=IPython",
        "--log-level=WARN", "main.py",
    ], cwd=root, check=True)
