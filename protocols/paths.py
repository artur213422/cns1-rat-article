from pathlib import Path

def find_project_root(marker: str = "notebooks") -> Path:
    """
    Walk upwards from this file until a directory containing `marker` is found.
    """
    root = Path(__file__).resolve()
    while not (root / marker).exists():
        if root.parent == root:
            raise RuntimeError(
                f"Could not find project root containing '{marker}'"
            )
        root = root.parent
    return root

ROOT = find_project_root()


INKSCAPE = r"C:\Program Files\WindowsApps\25415Inkscape.Inkscape_1.4.30.0_x64__9waqn51p1ttv2\VFS\ProgramFilesX64\Inkscape\bin\inkscape.exe"
