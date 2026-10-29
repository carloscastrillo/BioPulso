"""Render each OpenSCAD part using argument arrays (works on Windows and Linux)."""
import argparse
import subprocess
from pathlib import Path

PARTS = ["base", "lid", "tray", "hood", "stake", "trap_frame", "trap_clip", "camera_bracket"]
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--openscad", default="openscad")
    args = parser.parse_args()
    output = ROOT / "hardware" / "stl"
    output.mkdir(exist_ok=True)
    for part in PARTS:
        subprocess.run([args.openscad, "-o", str(output / f"{part}.stl"), "-D", f'part="{part}"',
                        str(ROOT / "hardware" / "biopulso.scad")], check=True)
        if (output / f"{part}.stl").stat().st_size < 100:
            raise RuntimeError(f"Exportación vacía: {part}")
    print(f"{len(PARTS)} piezas exportadas. Ajuste mecánico e impresión física pendientes.")


if __name__ == "__main__":
    main()
