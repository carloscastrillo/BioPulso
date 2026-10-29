"""Local entry point: python tools/manage.py init|serve|backup."""
import argparse
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))


def main():
    parser = argparse.ArgumentParser(description="Preparar y ejecutar BioPulso")
    parser.add_argument("command", choices=["init", "serve", "backup"])
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    secret_file = args.data / "admin-token.txt"
    if args.command == "init":
        try:
            with secret_file.open("x", encoding="utf-8") as f:
                f.write(secrets.token_urlsafe(40))
            if os.name != "nt":
                secret_file.chmod(0o600)
            print(f"Preparado. Clave local en {secret_file}. No la subas a GitHub.")
        except FileExistsError:
            print("Ya existe una clave. Se conserva.")
    elif args.command == "serve":
        import uvicorn
        from biopulso.app import create_app

        token = os.environ.get("BIOPULSO_ADMIN_TOKEN")
        if not token and secret_file.exists():
            token = secret_file.read_text(encoding="utf-8").strip()
        app = create_app(args.data, token)
        print(f"Panel: http://{args.host}:{args.port}. Clave en {secret_file} o variable de entorno.")
        uvicorn.run(app, host=args.host, port=args.port, access_log=False)
    elif args.command == "backup":
        import sqlite3

        if not args.output or args.output.exists():
            parser.error("Usa --output con una ruta nueva para la copia")
        database = args.data / "biopulso.sqlite3"
        if not database.exists():
            parser.error("La base de datos todavía no existe")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        # SQLite backup includes WAL data coherently, unlike copying only the main file.
        with sqlite3.connect(database) as source, sqlite3.connect(args.output) as target:
            source.backup(target)
        print(f"Copia consistente creada: {args.output}")


if __name__ == "__main__":
    main()
