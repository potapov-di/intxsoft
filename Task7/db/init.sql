CREATE TABLE IF NOT EXISTS pages (
    id         SERIAL PRIMARY KEY,
    slug       TEXT        NOT NULL UNIQUE,
    title      TEXT        NOT NULL,
    blocks     JSONB       NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO pages (slug, title, blocks) VALUES
  ('promo', 'Акция недели',
   '[{"type":"hero","title":"Скидки до 50%","subtitle":"Только до воскресенья"},
     {"type":"text","text":"Успейте купить любимые товары по сниженным ценам."},
     {"type":"cta","label":"Перейти в каталог","href":"#catalog"}]'::jsonb),
  ('event', 'День открытых дверей',
   '[{"type":"hero","title":"Приходите к нам в гости"},
     {"type":"text","text":"Экскурсии, мастер-классы и встречи с преподавателями."}]'::jsonb),
  ('about', 'О проекте',
   '[{"type":"text","text":"Конструктор коротких лендингов: учебный проект."}]'::jsonb)
ON CONFLICT (slug) DO NOTHING;
