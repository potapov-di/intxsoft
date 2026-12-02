import unittest

from app import create_app
from repository import DuplicateSlug


class FakeRepo:
    def __init__(self, healthy=True):
        self.pages = {}
        self.healthy = healthy

    def ping(self):
        if not self.healthy:
            raise RuntimeError("db down")

    def create(self, slug, title, blocks):
        if slug in self.pages:
            raise DuplicateSlug(slug)
        page = {"id": len(self.pages) + 1, "slug": slug, "title": title, "blocks": blocks,
                "created_at": "2026-01-01T00:00:00", "updated_at": "2026-01-01T00:00:00"}
        self.pages[slug] = page
        return page

    def get(self, slug):
        return self.pages.get(slug)

    def list(self):
        return [{k: p[k] for k in ("id", "slug", "title", "updated_at")} for p in self.pages.values()]

    def update(self, slug, title, blocks):
        if slug not in self.pages:
            return None
        self.pages[slug].update(title=title, blocks=blocks)
        return self.pages[slug]

    def delete(self, slug):
        return self.pages.pop(slug, None) is not None


HERO = {"type": "hero", "title": "Весенняя распродажа"}


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.repo = FakeRepo()
        self.client = create_app(self.repo).test_client()

    def create(self, slug="spring-sale", title="Распродажа", blocks=None):
        return self.client.post("/api/pages", json={
            "slug": slug, "title": title, "blocks": [HERO] if blocks is None else blocks})

    # --- health ---
    def test_health_ok(self):
        r = self.client.get("/health")
        self.assertEqual((r.status_code, r.get_json()), (200, {"status": "ok"}))

    def test_health_unavailable_when_db_down(self):
        client = create_app(FakeRepo(healthy=False)).test_client()
        self.assertEqual(client.get("/health").status_code, 503)

    # --- create ---
    def test_create_page(self):
        r = self.create()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.headers["Location"], "/api/pages/spring-sale")
        body = r.get_json()
        self.assertEqual(body["slug"], "spring-sale")
        self.assertEqual(body["blocks"], [HERO])

    def test_create_without_blocks_defaults_to_empty_list(self):
        r = self.client.post("/api/pages", json={"slug": "empty", "title": "Пустая"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["blocks"], [])

    def test_create_duplicate_slug_conflicts(self):
        self.create()
        self.assertEqual(self.create().status_code, 409)

    def test_create_validation_errors(self):
        cases = [
            {"slug": "Bad Slug", "title": "t"},
            {"slug": "ok", "title": "   "},
            {"slug": "ok"},
            {"slug": "ok", "title": "t", "blocks": "nope"},
            {"slug": "ok", "title": "t", "blocks": [{"type": "video"}]},
            {"slug": "ok", "title": "t", "blocks": ["hero"]},
        ]
        for payload in cases:
            with self.subTest(payload=payload):
                self.assertEqual(self.client.post("/api/pages", json=payload).status_code, 400)
        self.assertEqual(self.repo.pages, {})

    def test_create_rejects_non_json_body(self):
        r = self.client.post("/api/pages", data="not json", content_type="text/plain")
        self.assertEqual(r.status_code, 400)

    # --- read ---
    def test_get_page(self):
        self.create()
        r = self.client.get("/api/pages/spring-sale")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["title"], "Распродажа")

    def test_get_unknown_page_returns_404(self):
        self.assertEqual(self.client.get("/api/pages/ghost").status_code, 404)

    def test_list_pages(self):
        self.create("a-page", "A")
        self.create("b-page", "B")
        r = self.client.get("/api/pages")
        self.assertEqual([p["slug"] for p in r.get_json()], ["a-page", "b-page"])
        self.assertNotIn("blocks", r.get_json()[0])

    # --- update / delete ---
    def test_update_page(self):
        self.create()
        r = self.client.put("/api/pages/spring-sale", json={"title": "Новое", "blocks": []})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["title"], "Новое")
        self.assertEqual(self.client.get("/api/pages/spring-sale").get_json()["blocks"], [])

    def test_update_unknown_page_returns_404(self):
        r = self.client.put("/api/pages/ghost", json={"title": "x", "blocks": []})
        self.assertEqual(r.status_code, 404)

    def test_update_validation_error(self):
        self.create()
        r = self.client.put("/api/pages/spring-sale", json={"title": "", "blocks": []})
        self.assertEqual(r.status_code, 400)

    def test_delete_page(self):
        self.create()
        self.assertEqual(self.client.delete("/api/pages/spring-sale").status_code, 204)
        self.assertEqual(self.client.get("/api/pages/spring-sale").status_code, 404)

    def test_delete_unknown_page_returns_404(self):
        self.assertEqual(self.client.delete("/api/pages/ghost").status_code, 404)

    def test_cyrillic_is_not_escaped_in_json(self):
        self.create()
        raw = self.client.get("/api/pages/spring-sale").get_data(as_text=True)
        self.assertIn("Распродажа", raw)


if __name__ == "__main__":
    unittest.main()
