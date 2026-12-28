-- dynamic project previews: per-item preview metadata (all optional; empty = infer from the links already on the item)
alter table items add column if not exists project_type text not null default '';
alter table items add column if not exists category text not null default '';
alter table items add column if not exists status text not null default '';
alter table items add column if not exists featured boolean not null default false;
alter table items add column if not exists tech text not null default '';
alter table items add column if not exists images jsonb not null default '[]'::jsonb;
alter table items add column if not exists preview_image text not null default '';
