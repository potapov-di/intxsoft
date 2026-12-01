"""Собирает статическую страницу public/index.html: описание, диаграмма и пример работы очереди.

Это шаг CD: страница публикуется на GitHub Pages только с ветки main.
"""
import html
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from task_queue import TaskQueue  # noqa: E402

SCENARIO = [
    ("Сдать лабораторную №1", False),
    ("Починить упавший деплой", True),
    ("Ответить на письмо", False),
    ("Исправить критичный баг", True),
]

DIAGRAM = """flowchart TD
    add["add(task, urgent)"] -->|urgent=True| U["Срочная очередь (FIFO)"]
    add -->|urgent=False| N["Обычная очередь (FIFO)"]
    pop["pop()"] --> Q{"Срочная очередь не пуста?"}
    Q -->|да| U
    Q -->|нет| R{"Обычная очередь не пуста?"}
    R -->|да| N
    R -->|нет| E["IndexError: queue is empty"]"""


def run_scenario():
    q = TaskQueue()
    added = []
    for name, urgent in SCENARIO:
        q.add(name, urgent=urgent)
        added.append((name, urgent))
    popped = []
    while not q.is_empty():
        popped.append(q.pop())
    return added, popped


def render() -> str:
    added, popped = run_scenario()
    added_rows = "\n".join(
        f"<li>{html.escape(n)} {'<b>(срочная)</b>' if u else ''}</li>" for n, u in added
    )
    popped_rows = "\n".join(f"<li>{html.escape(n)}</li>" for n in popped)
    version = os.environ.get("GITHUB_SHA", "local")[:7]
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Очередь задач с приоритетом</title>
  <style>
    body {{ font-family: sans-serif; max-width: 760px; margin: 32px auto; padding: 0 16px; line-height: 1.5; }}
    code, pre {{ background: #f3f3f3; padding: 2px 4px; }}
    footer {{ margin-top: 32px; color: #666; font-size: 14px; }}
  </style>
</head>
<body>
  <h1>Очередь задач (FIFO) с приоритетом</h1>
  <p>Срочные задачи извлекаются раньше обычных; внутри каждого приоритета порядок
  строго по времени добавления (FIFO).</p>

  <h2>Диаграмма поведения</h2>
  <pre class="mermaid">
{DIAGRAM}
  </pre>

  <h2>Пример работы (результат реального запуска кода при сборке)</h2>
  <h3>Добавлено в таком порядке</h3>
  <ol>
{added_rows}
  </ol>
  <h3>Извлечено в таком порядке</h3>
  <ol>
{popped_rows}
  </ol>

  <footer>Версия (commit): <code>{version}</code></footer>
  <script type="module">
    import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs";
    mermaid.initialize({{ startOnLoad: true }});
  </script>
</body>
</html>
"""


if __name__ == "__main__":
    out = Path("public")
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(render(), encoding="utf-8")
    print("Site built:", out / "index.html")
