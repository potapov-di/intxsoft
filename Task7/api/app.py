"""REST API метаданных лендингов: CRUD страниц (slug, title, blocks)."""
import re

from flask import Flask, jsonify, request

from repository import DuplicateSlug, PgRepo

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
BLOCK_TYPES = {"hero", "text", "image", "cta"}
MAX_SLUG = 64
MAX_TITLE = 200


def validate_slug(slug):
    if not isinstance(slug, str) or len(slug) > MAX_SLUG or not SLUG_RE.match(slug):
        return "slug must match [a-z0-9-], e.g. 'spring-sale' (max 64 chars)"
    return None


def validate_title(title):
    if not isinstance(title, str) or not title.strip() or len(title.strip()) > MAX_TITLE:
        return "title must be a non-empty string (max 200 chars)"
    return None


def validate_blocks(blocks):
    if not isinstance(blocks, list):
        return "blocks must be a list"
    for i, block in enumerate(blocks):
        if not isinstance(block, dict) or block.get("type") not in BLOCK_TYPES:
            return f"blocks[{i}] must be an object with type one of {sorted(BLOCK_TYPES)}"
    return None


def create_app(repo) -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.json.sort_keys = False

    def error(message, status):
        return jsonify(error=message), status

    def json_object():
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else None

    @app.get("/health")
    def health():
        try:
            repo.ping()
        except Exception:
            return jsonify(status="unavailable"), 503
        return jsonify(status="ok")

    @app.post("/api/pages")
    def create_page():
        data = json_object()
        if data is None:
            return error("JSON object expected", 400)
        slug, title, blocks = data.get("slug"), data.get("title"), data.get("blocks", [])
        problem = validate_slug(slug) or validate_title(title) or validate_blocks(blocks)
        if problem:
            return error(problem, 400)
        try:
            page = repo.create(slug, title.strip(), blocks)
        except DuplicateSlug:
            return error(f"page '{slug}' already exists", 409)
        return jsonify(page), 201, {"Location": f"/api/pages/{slug}"}

    @app.get("/api/pages")
    def list_pages():
        return jsonify(repo.list())

    @app.get("/api/pages/<slug>")
    def get_page(slug):
        page = repo.get(slug)
        if page is None:
            return error("page not found", 404)
        return jsonify(page)

    @app.put("/api/pages/<slug>")
    def update_page(slug):
        data = json_object()
        if data is None:
            return error("JSON object expected", 400)
        title, blocks = data.get("title"), data.get("blocks", [])
        problem = validate_title(title) or validate_blocks(blocks)
        if problem:
            return error(problem, 400)
        page = repo.update(slug, title.strip(), blocks)
        if page is None:
            return error("page not found", 404)
        return jsonify(page)

    @app.delete("/api/pages/<slug>")
    def delete_page(slug):
        if not repo.delete(slug):
            return error("page not found", 404)
        return "", 204

    return app


def create_app_from_env() -> Flask:
    """Фабрика для gunicorn: настройки БД берутся из переменных окружения."""
    return create_app(PgRepo.from_env())
