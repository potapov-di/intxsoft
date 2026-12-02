"""Слой хранения: PostgreSQL через psycopg 3.

psycopg импортируется лениво, чтобы модуль app можно было тестировать
без драйвера (в тестах используется фейковый репозиторий).
"""
import os


class DuplicateSlug(Exception):
    """Страница с таким slug уже существует."""


COLUMNS = "id, slug, title, blocks, created_at, updated_at"


def _serialize(row: dict) -> dict:
    row = dict(row)
    for key in ("created_at", "updated_at"):
        if row.get(key) is not None:
            row[key] = row[key].isoformat()
    return row


class PgRepo:
    def __init__(self, conninfo: str) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from psycopg.types.json import Jsonb

        self._psycopg = psycopg
        self._dict_row = dict_row
        self._jsonb = Jsonb
        self._conninfo = conninfo

    @classmethod
    def from_env(cls) -> "PgRepo":
        from psycopg.conninfo import make_conninfo

        return cls(
            make_conninfo(
                host=os.environ.get("POSTGRES_HOST", "db"),
                port=os.environ.get("POSTGRES_PORT", "5432"),
                dbname=os.environ["POSTGRES_DB"],
                user=os.environ["POSTGRES_USER"],
                password=os.environ["POSTGRES_PASSWORD"],
                connect_timeout="5",
            )
        )

    def _connect(self):
        return self._psycopg.connect(self._conninfo, row_factory=self._dict_row)

    def ping(self) -> None:
        with self._connect() as conn:
            conn.execute("SELECT 1")

    def create(self, slug: str, title: str, blocks: list) -> dict:
        try:
            with self._connect() as conn:
                row = conn.execute(
                    f"INSERT INTO pages (slug, title, blocks) VALUES (%s, %s, %s) "
                    f"RETURNING {COLUMNS}",
                    (slug, title, self._jsonb(blocks)),
                ).fetchone()
        except self._psycopg.errors.UniqueViolation:
            raise DuplicateSlug(slug)
        return _serialize(row)

    def get(self, slug: str):
        with self._connect() as conn:
            row = conn.execute(
                f"SELECT {COLUMNS} FROM pages WHERE slug = %s", (slug,)
            ).fetchone()
        return _serialize(row) if row else None

    def list(self) -> list:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, slug, title, updated_at FROM pages ORDER BY id"
            ).fetchall()
        return [_serialize(r) for r in rows]

    def update(self, slug: str, title: str, blocks: list):
        with self._connect() as conn:
            row = conn.execute(
                f"UPDATE pages SET title = %s, blocks = %s, updated_at = now() "
                f"WHERE slug = %s RETURNING {COLUMNS}",
                (title, self._jsonb(blocks), slug),
            ).fetchone()
        return _serialize(row) if row else None

    def delete(self, slug: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM pages WHERE slug = %s", (slug,))
            return cur.rowcount > 0
