"""Check tracked documentation links and accidental publication of local secrets."""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def main():
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    files = [p for p in files if p]
    errors = []
    admin_file = ROOT / "data" / "admin-token.txt"
    local_secret = admin_file.read_bytes().strip() if admin_file.exists() else None
    for name in files:
        path = ROOT / name
        if name.startswith(("data/", ".tools/", ".venv/")) or path.name in ("secrets.h", "config.local.h", ".env"):
            errors.append(f"Archivo privado versionado: {name}")
        raw = path.read_bytes()
        if local_secret and local_secret in raw:
            errors.append(f"Clave administrador en archivo: {name}")
        if path.suffix in (".png", ".stl"):
            continue
        text = raw.decode("utf-8-sig")
        if re.search(r"gh[pousr]_[A-Za-z0-9_]{24,}", text):
            errors.append(f"Posible token GitHub: {name}")
        if path.suffix == ".md":
            for target in re.findall(r"\]\(([^)]+)\)", text):
                if target.startswith(("http:", "https:", "#", "mailto:")):
                    continue
                destination = path.parent / unquote(target.split("#")[0])
                if not destination.exists():
                    errors.append(f"Enlace local roto: {name} -> {target}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"{len(files)} archivos: enlaces locales válidos; sin archivos privados ni clave local versionados.")


if __name__ == "__main__":
    main()
