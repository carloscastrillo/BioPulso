import hashlib
import json
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from .models import LabSample, NodeCreate, NodeUpdate, Reading, TrapCalibration
from .storage import Store, unpack_reading
from .vision import analyze_image, decode_image, make_baseline

ROOT = Path(__file__).parent
PROFILES = json.loads((ROOT / "profiles.json").read_text(encoding="utf-8"))
PROFILE_IDS = {p["id"] for p in PROFILES}


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Claves JSON duplicadas")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"Número JSON no estándar: {value}")


class BoundedBody:
    """Bound chunked as well as fixed-size requests before JSON/image parsing."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in ("POST", "PATCH", "PUT"):
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        is_image = scope["path"].endswith("/trap/image")
        limit = 2 * 1024 * 1024 if is_image else 16 * 1024
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body.extend(message.get("body", b""))
            if len(body) > limit:
                return await JSONResponse({"detail": "Cuerpo demasiado grande"}, 413)(scope, receive, send)
            if not message.get("more_body", False):
                break
        if body and not is_image:
            if not headers.get(b"content-type", b"").startswith(b"application/json"):
                return await JSONResponse({"detail": "Se requiere application/json"}, 415)(scope, receive, send)
            try:
                json.loads(body, object_pairs_hook=unique_object, parse_constant=reject_constant)
            except (ValueError, UnicodeDecodeError):
                return await JSONResponse({"detail": "JSON inválido, duplicado o no finito"}, 422)(scope, receive, send)
        delivered = False

        async def replay():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, replay, send)


def observation(node, reading):
    if reading is None:
        return {"status": "no_data", "messages": ["Aún no hay lecturas"]}
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(reading["received_at"])).total_seconds()
    if reading.get("observed_at"):
        age = max(age, (datetime.now(timezone.utc) - datetime.fromisoformat(reading["observed_at"])).total_seconds())
    if age > node["stale_after_minutes"] * 60:
        return {"status": "stale", "messages": ["Sin comunicación reciente; no se puede valorar el estado actual"]}
    messages = []
    if not reading.get("observed_at"):
        messages.append("Fecha de muestreo desconocida; recepción reciente no garantiza medida reciente")
    moisture = reading["soil_moisture_pct"]
    if moisture is None:
        messages.append("Humedad sin calibrar o sensor no disponible")
    if moisture is not None and node["moisture_low"] is not None and moisture < node["moisture_low"]:
        messages.append("Humedad por debajo de tu umbral local; comprueba antes de regar")
    if moisture is not None and node["moisture_high"] is not None and moisture > node["moisture_high"]:
        messages.append("Humedad por encima de tu umbral local; revisa drenaje")
    if reading["soil_temp_c"] is None:
        messages.append("Temperatura del suelo no disponible")
    if moisture is not None and node["moisture_low"] is None and node["moisture_high"] is None:
        messages.append("Sin umbrales locales de humedad configurados")
    return {"status": "review" if messages else "observing", "messages": messages or ["Lecturas dentro de tus umbrales; no equivale a diagnóstico de salud"]}


def create_app(data_dir=None, admin_token=None):
    token = admin_token or os.environ.get("BIOPULSO_ADMIN_TOKEN", "")
    if len(token) < 32:
        raise RuntimeError("Configura BIOPULSO_ADMIN_TOKEN con al menos 32 caracteres aleatorios")
    store = Store(Path(data_dir or os.environ.get("BIOPULSO_DATA_DIR", "data")) / "biopulso.sqlite3")
    app = FastAPI(title="BioPulso", version="0.1.0", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.store = store
    app.add_middleware(BoundedBody)
    bearer = HTTPBearer(auto_error=False)

    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' blob:; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'none'"
        return response

    def authenticate(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
        if not credentials or credentials.scheme.lower() != "bearer":
            raise HTTPException(401, "Credencial requerida")
        supplied = digest(credentials.credentials)
        if secrets.compare_digest(supplied, digest(token)):
            return "admin"
        with store.connect() as db:
            row = db.execute("SELECT node_id FROM nodes WHERE token_hash=?", (supplied,)).fetchone()
        if not row:
            raise HTTPException(401, "Credencial inválida")
        return row["node_id"]

    def admin(identity=Depends(authenticate)):
        if identity != "admin":
            raise HTTPException(403, "Se requiere administrador")
        return identity

    def owned(node_id, identity):
        if identity not in ("admin", node_id):
            raise HTTPException(403, "La credencial pertenece a otro nodo")
        return get_node(node_id)

    def get_node(node_id):
        row = store.node(node_id)
        if row is None:
            raise HTTPException(404, "Nodo no encontrado")
        return row

    @app.get("/healthz")
    def health():
        return {"status": "ok", "version": "0.1.0"}

    @app.get("/api/v1/profiles", dependencies=[Depends(admin)])
    def profiles():
        return PROFILES

    @app.post("/api/v1/nodes", status_code=201, dependencies=[Depends(admin)])
    def create_node(payload: NodeCreate):
        if payload.node_id == "admin":
            raise HTTPException(422, "Identificador reservado")
        if payload.profile_id not in PROFILE_IDS:
            raise HTTPException(422, "Perfil desconocido")
        if payload.parent_node_id:
            parent = get_node(payload.parent_node_id)
            if parent["kind"] != "sensor" or payload.kind != "camera":
                raise HTTPException(422, "Una cámara puede asociarse a un nodo sensor")
        secret = secrets.token_urlsafe(32)
        try:
            with store.connect() as db:
                db.execute("INSERT INTO nodes(node_id,label,kind,profile_id,parent_node_id,token_hash,created_at,stale_after_minutes) VALUES(?,?,?,?,?,?,?,?)",
                           (payload.node_id, payload.label, payload.kind, payload.profile_id, payload.parent_node_id, digest(secret), now(), 2160 if payload.kind == "camera" else 30))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "El nodo ya existe") from None
        return {**payload.model_dump(), "token": secret}

    @app.post("/api/v1/nodes/{node_id}/rotate-token", dependencies=[Depends(admin)])
    def rotate(node_id: str):
        get_node(node_id)
        secret = secrets.token_urlsafe(32)
        with store.connect() as db:
            db.execute("UPDATE nodes SET token_hash=? WHERE node_id=?", (digest(secret), node_id))
        return {"node_id": node_id, "token": secret}

    @app.patch("/api/v1/nodes/{node_id}", dependencies=[Depends(admin)])
    def update_node(node_id: str, payload: NodeUpdate):
        node = get_node(node_id)
        fields = payload.model_dump(exclude_unset=True)
        for required in ("label", "profile_id", "stale_after_minutes", "trap_review_pct"):
            if required in fields and fields[required] is None:
                raise HTTPException(422, f"{required} no puede ser null")
        if fields.get("profile_id", node["profile_id"]) not in PROFILE_IDS:
            raise HTTPException(422, "Perfil desconocido")
        merged = {**node, **fields}
        if merged["moisture_low"] is not None and merged["moisture_high"] is not None and merged["moisture_low"] >= merged["moisture_high"]:
            raise HTTPException(422, "El límite inferior debe ser menor que el superior")
        if fields:
            with store.connect() as db:
                db.execute("UPDATE nodes SET " + ",".join(f"{key}=?" for key in fields) + " WHERE node_id=?", (*fields.values(), node_id))
        return {"updated": node_id}

    @app.get("/api/v1/nodes", dependencies=[Depends(admin)])
    def list_nodes():
        with store.connect() as db:
            nodes = [dict(row) for row in db.execute("SELECT * FROM nodes ORDER BY node_id")]
            for node in nodes:
                node.pop("token_hash")
                row = db.execute("SELECT * FROM readings WHERE node_id=? ORDER BY id DESC LIMIT 1", (node["node_id"],)).fetchone()
                node["latest"] = unpack_reading(row) if row else None
                node["observation"] = observation(node, node["latest"])
                trap = db.execute("SELECT received_at,result FROM traps WHERE node_id=?", (node["node_id"],)).fetchone()
                node["trap"] = {"received_at": trap["received_at"], **json.loads(trap["result"])} if trap else None
                if node["kind"] == "camera" and trap:
                    age = (datetime.now(timezone.utc) - datetime.fromisoformat(trap["received_at"])).total_seconds()
                    stale = age > node["stale_after_minutes"] * 60
                    node["observation"] = {"status": "stale" if stale else "observing", "messages": ["Imagen antigua" if stale else "Última captura recibida; consulta calidad visual"]}
                    result = node["trap"]
                    if not stale and result["status"] != "ok":
                        node["observation"] = {"status": "review", "messages": ["Ocupación desconocida: revisa imagen, iluminación y calibración"]}
                    elif not stale and result["coverage_pct"] >= node["trap_review_pct"]:
                        node["observation"] = {"status": "review", "messages": ["Trampa por encima de tu umbral visual; comprueba si requiere sustitución"]}
                lab = db.execute("SELECT * FROM labs WHERE node_id=? ORDER BY id DESC LIMIT 1", (node["node_id"],)).fetchone()
                node["lab"] = json.loads(lab["payload"]) if lab else None
        return nodes

    @app.post("/api/v1/readings")
    def ingest(payload: Reading, identity=Depends(authenticate)):
        node = owned(payload.node_id, identity)
        if node["kind"] != "sensor":
            raise HTTPException(422, "Un nodo cámara no acepta lecturas de suelo")
        data = payload.model_dump_json()
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT payload FROM readings WHERE node_id=? AND boot_id=? AND sequence=?", (payload.node_id, payload.boot_id, payload.sequence)).fetchone()
            if existing:
                if existing["payload"] != data:
                    raise HTTPException(409, "La secuencia existe con otro contenido")
                return JSONResponse({"accepted": True, "duplicate": True}, 200)
            db.execute("INSERT INTO readings(node_id,boot_id,sequence,received_at,payload) VALUES(?,?,?,?,?)", (payload.node_id, payload.boot_id, payload.sequence, now(), data))
            db.execute("DELETE FROM readings WHERE node_id=? AND id NOT IN (SELECT id FROM readings WHERE node_id=? ORDER BY id DESC LIMIT 10000)", (payload.node_id, payload.node_id))
        return JSONResponse({"accepted": True, "duplicate": False}, 201)

    @app.get("/api/v1/nodes/{node_id}/readings", dependencies=[Depends(admin)])
    def history(node_id: str, limit: int = Query(default=100, ge=1, le=1000)):
        get_node(node_id)
        with store.connect() as db:
            return [unpack_reading(row) for row in db.execute("SELECT * FROM readings WHERE node_id=? ORDER BY id DESC LIMIT ?", (node_id, limit))]

    @app.post("/api/v1/nodes/{node_id}/lab", status_code=201, dependencies=[Depends(admin)])
    def lab_sample(node_id: str, payload: LabSample):
        get_node(node_id)
        with store.connect() as db:
            db.execute("INSERT INTO labs(node_id,received_at,payload) VALUES(?,?,?)", (node_id, now(), payload.model_dump_json()))
        return {"saved": True, **payload.model_dump()}

    @app.post("/api/v1/nodes/{node_id}/trap/image")
    async def trap_image(node_id: str, request: Request, identity=Depends(authenticate)):
        node = owned(node_id, identity)
        if node["kind"] != "camera":
            raise HTTPException(422, "Las imágenes requieren un nodo cámara")
        if request.headers.get("content-type", "").split(";")[0] != "image/jpeg":
            raise HTTPException(415, "Se requiere image/jpeg")
        raw = await request.body()
        if not raw.startswith(b"\xff\xd8"):
            raise HTTPException(422, "El cuerpo debe ser un JPEG real")
        try:
            image = await run_in_threadpool(decode_image, raw)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from None
        def process_image():
            # Reference changes and image results must be consistent under concurrency.
            with store.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                previous = db.execute("SELECT calibration FROM traps WHERE node_id=?", (node_id,)).fetchone()
                calibration = previous["calibration"] if previous else None
                result = {"status": "uncalibrated", "coverage_pct": None, "reason": "Selecciona tarjeta nueva y ROI", "quality": {}}
                if calibration:
                    result = analyze_image(image, json.loads(calibration))
                db.execute("INSERT INTO traps(node_id,image,received_at,calibration,result) VALUES(?,?,?,?,?) ON CONFLICT(node_id) DO UPDATE SET image=excluded.image,received_at=excluded.received_at,result=excluded.result",
                           (node_id, raw, now(), calibration, json.dumps(result, allow_nan=False)))
                return result
        return await run_in_threadpool(process_image)

    @app.post("/api/v1/nodes/{node_id}/trap/calibrate", dependencies=[Depends(admin)])
    def trap_calibrate(node_id: str, payload: TrapCalibration):
        get_node(node_id)
        with store.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT image FROM traps WHERE node_id=?", (node_id,)).fetchone()
            if row is None:
                raise HTTPException(409, "Sube primero una foto de la tarjeta nueva")
            try:
                calibration = make_baseline(decode_image(row["image"]), payload.roi)
                result = analyze_image(decode_image(row["image"]), calibration)
            except (ValueError, ValidationError) as exc:
                raise HTTPException(422, str(exc)) from None
            db.execute("UPDATE traps SET calibration=?, result=? WHERE node_id=?", (json.dumps(calibration, allow_nan=False), json.dumps(result, allow_nan=False), node_id))
        return {"calibrated": True, "result": result}

    @app.get("/api/v1/nodes/{node_id}/trap/image", dependencies=[Depends(admin)])
    def get_trap_image(node_id: str):
        get_node(node_id)
        with store.connect() as db:
            row = db.execute("SELECT image FROM traps WHERE node_id=?", (node_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Sin imagen")
        return Response(bytes(row["image"]), media_type="image/jpeg")

    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

    @app.get("/")
    def index():
        return FileResponse(ROOT / "static" / "index.html")

    return app
