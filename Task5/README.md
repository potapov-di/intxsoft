# Задача 23: Тема оформления статического блога (CSS)

**Студент:** <Потапов Д.И.>

### 23. Тема оформления статического блога (CSS)

Общий CSS-файл. Ветка `dark-theme` меняет цвета и отступы; ветка `compact-layout` правит те же селекторы под компактную вёрстку. Разрешите конфликт стилей, покажите итоговый вид (скрином или кратким описанием).

---

## Ход работы

### 1. Структура репозитория

| Файл | Назначение |
|------|------------|
| `index.html` | Страница блога: шапка и два поста (`.site-header`, `.post`) |
| `style.css` | Общий файл стилей — именно в нём возникает конфликт |
| `README.md` | Отчёт |

### 2. Локальный репозиторий и начальные коммиты на `main`

```bash
git init -b main
git add index.html
git commit -m "Add blog skeleton: index.html with two posts"
git add style.css
git commit -m "Add base stylesheet (light theme, regular spacing)"
git add README.md
git commit -m "Add short README stub"
```

Базовый `style.css` — светлая тема с обычными отступами (`body`, `.site-header`, `.post`, `.post h2`, `a`).

### 3. Две рабочие ветки от одного коммита `main`

**Ветка `dark-theme`** — тёмная тема, отступы увеличены:

```bash
git switch -c dark-theme
# правки style.css
git commit -am "dark-theme: switch palette to dark colors"
git commit -am "dark-theme: increase paddings and margins for dark look"
```

**Ветка `compact-layout`** — компактная вёрстка (создана от того же коммита `main`):

```bash
git switch main
git switch -c compact-layout
# правки style.css
git commit -am "compact-layout: tighter body width, margins and line-height"
git commit -am "compact-layout: compact post cards and smaller headings"
```

Что именно меняет каждая ветка в одних и тех же селекторах:

| Селектор / свойство | База | `dark-theme` | `compact-layout` |
|---------------------|------|--------------|------------------|
| `body` `background` / `color` | `#ffffff` / `#222222` | `#121212` / `#e6e6e6` | не меняет |
| `body` `line-height` / `max-width` | `1.7` / `720px` | не меняет | `1.4` / `640px` |
| `body` `margin` / `padding` | `40px auto` / `0 20px` | `48px auto` / `0 28px` | `16px auto` / `0 12px` |
| `.site-header` `padding` | `24px 0` | `32px 0` | `12px 0` |
| `.post` `margin` / `padding` | `32px 0` / `24px` | `40px 0` / `28px` | `16px 0` / `12px` |
| `.post` `background` | `#fafafa` | `#1e1e1e` | не меняет |
| `.post h2` `color` / `font-size` | `#1a1a1a` / `28px` | `#ffffff` / не меняет | не меняет / `22px` |

Отступы (`margin`, `padding`) обе ветки меняют **в одних и тех же строках, но по-разному** — это содержательный конфликт, а не просто соседние правки.

### 4. Слияние: используем `merge`

Сначала сливаем `dark-theme` (конфликта нет, так как `main` ещё не менялся), затем `compact-layout`:

```bash
git switch main
git merge --no-ff -m "Merge branch 'dark-theme' into main" dark-theme
git merge compact-layout
```

Результат второго слияния:

```
Auto-merging style.css
CONFLICT (content): Merge conflict in style.css
Automatic merge failed; fix conflicts and then commit the result.
```

`git status -sb` показывает `UU style.css` (изменён обеими сторонами).

### 5. Конфликтные маркеры

Git не смог автоматически объединить правки, потому что обе ветки изменили соседние и пересекающиеся строки. Файл `style.css` после неудачного слияния:

```css
body {
  font-family: Georgia, serif;
<<<<<<< HEAD
  background: #121212;
  color: #e6e6e6;
  line-height: 1.7;
  max-width: 720px;
  margin: 48px auto;
  padding: 0 28px;
}

.site-header {
  border-bottom: 1px solid #333333;
  padding: 32px 0;
}

.post {
  margin: 40px 0;
  padding: 28px;
  background: #1e1e1e;
}

.post h2 {
  color: #ffffff;
  font-size: 28px;
=======
  background: #ffffff;
  color: #222222;
  line-height: 1.4;
  max-width: 640px;
  margin: 16px auto;
  padding: 0 12px;
}

.site-header {
  border-bottom: 1px solid #dddddd;
  padding: 12px 0;
}

.post {
  margin: 16px 0;
  padding: 12px;
  background: #fafafa;
}

.post h2 {
  color: #1a1a1a;
  font-size: 22px;
>>>>>>> compact-layout
}

a {
  color: #6ea8ff;
}
```

- Блок между `<<<<<<< HEAD` и `=======` — версия `main` (с уже влитой тёмной темой).
- Блок между `=======` и `>>>>>>> compact-layout` — версия ветки `compact-layout`.

### 6. Как разрешили конфликт

Принцип: **цвета берём из тёмной темы, размеры и отступы — из компактной вёрстки**, так как это две ортогональные задачи. Маркеры удалены, файл собран вручную:

| Свойство | Выбрано | Из какой ветки |
|----------|---------|----------------|
| `body` `background`, `color` | `#121212`, `#e6e6e6` | `dark-theme` |
| `body` `line-height`, `max-width`, `margin`, `padding` | `1.4`, `640px`, `16px auto`, `0 12px` | `compact-layout` |
| `.site-header` `border-bottom` | `#333333` | `dark-theme` |
| `.site-header` `padding` | `12px 0` | `compact-layout` |
| `.post` `background` | `#1e1e1e` | `dark-theme` |
| `.post` `margin`, `padding` | `16px 0`, `12px` | `compact-layout` |
| `.post h2` `color` | `#ffffff` | `dark-theme` |
| `.post h2` `font-size` | `22px` | `compact-layout` |
| `a` `color` | `#6ea8ff` | `dark-theme` |

Итоговый `style.css`:

```css
body {
  font-family: Georgia, serif;
  background: #121212;
  color: #e6e6e6;
  line-height: 1.4;
  max-width: 640px;
  margin: 16px auto;
  padding: 0 12px;
}

.site-header {
  border-bottom: 1px solid #333333;
  padding: 12px 0;
}

.post {
  margin: 16px 0;
  padding: 12px;
  background: #1e1e1e;
}

.post h2 {
  color: #ffffff;
  font-size: 22px;
}

a {
  color: #6ea8ff;
}
```

Проверка и фиксация (merge-коммит, история не переписывалась):

```bash
grep -n '<<<<<<<\|=======\|>>>>>>>' style.css   # пусто — маркеров не осталось
git add style.css
git commit -m "Merge branch 'compact-layout' into main: dark palette + compact spacing"
```

**Итоговый вид (описание).** Тёмная страница (фон `#121212`, светлый текст), узкая колонка 640 px с небольшими полями; шапка с тонкой тёмной линией и компактным отступом; посты — карточки цвета `#1e1e1e` с малыми отступами (12 px) и заголовками 22 px белого цвета; ссылки голубые (`#6ea8ff`).

### 7. Работа с удалённым репозиторием

Создайте пустой репозиторий на GitHub/GitLab (без README и `.gitignore`) и свяжите его с локальным:

```bash
git remote add origin https://github.com/<user>/<repo>.git
git push -u origin main dark-theme compact-layout
```

Проверка синхронизации с изменениями, сделанными из другого клона (имитация работы второго участника: клон репозитория, правка `index.html`, `git commit`, `git push origin main`; сделан коммит «Add footer to index.html», добавляющий `<footer>`):

```bash
git pull
```

Получилось fast-forward (локальных расхождений не было), в историю добавился коммит «Add footer to index.html».

Ссылка на репозиторий:https://github.com/potapov-di/Docker_Compose

### 8. История коммитов

`git log --oneline --graph --all`:

```
* ef3441c (HEAD -> compact-layout) Merge branch 'compact-layout' into main: dark p
alette + compact spacing
* 65d9a81 compact-layout: compact post cards and smaller headings
* 3447b63 compact-layout: tighter body width, margins and line-height
| * 52d5391 (dark-theme) dark-theme: increase paddings and margins for dark look
| * 81adb4e dark-theme: switch palette to dark colors
|/
* 4fd872a (main) Add short README stub
* 9e36bfc Add base stylesheet (light theme, regular spacing)
* 90bdd30 Add blog skeleton: index.html with two posts
```

На графе видны: начальные коммиты → две ветки → merge `dark-theme` → merge `compact-layout` с конфликтом (`fbc583a`) → синхронизация с remote.
