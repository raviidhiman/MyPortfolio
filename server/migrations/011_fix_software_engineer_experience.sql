-- Experience: make the Software Engineer row match the two existing internship rows exactly:
-- "Company (Location) · Dates" on one line, no expandable details, newest row first.
-- 010 skipped inserting when a "Software Engineer" row already existed (one was added by hand from the old admin form,
-- which saved only "Consulenza Creativa" at the bottom), so this heals that row in place or inserts it when missing.
with sec as (
  select id from sections where layout = 'experience' order by id limit 1
), target as (
  select i.id from items i join sec on i.section_id = sec.id
  where i.title = 'Software Engineer'
  order by i.id limit 1
), upd as (
  update items set
    body = 'Consulenza Creativa Pvt. Ltd. (Gurugram, Haryana) · Dec 2026 – Present',
    details = '',
    icon = 'briefcase',
    url = '',
    published = true,
    position = 0,
    updated_at = now()
  where id in (select id from target)
  returning id, section_id
), ins as (
  insert into items(section_id, title, body, details, icon, url, position, published)
  select sec.id, 'Software Engineer',
    'Consulenza Creativa Pvt. Ltd. (Gurugram, Haryana) · Dec 2026 – Present',
    '', 'briefcase', '', 0, true
  from sec
  where not exists (select 1 from target)
  returning id, section_id
), moved as (
  select id, section_id from upd union all select id, section_id from ins
)
update items set position = position + 1, updated_at = now()
where section_id in (select section_id from moved) and id not in (select id from moved);
