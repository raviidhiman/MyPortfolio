-- Experience: add the Software Engineer role at Consulenza Creativa Pvt. Ltd. (offer letter dated 17-12-2026, effective 10-12-2026) as the newest timeline row.
with sec as (
  select id from sections where layout = 'experience' order by id limit 1
), ins as (
  insert into items(section_id, title, body, details, icon, position, published)
  select sec.id,
    'Software Engineer',
    'Consulenza Creativa Pvt. Ltd. · Gurugram, Haryana · Dec 2026 – Present',
    'Building scalable web applications with React, Next.js, Node.js, Express and Python. Developing RESTful APIs, backend services and SQL database schemas and queries; debugging production issues; optimising performance, responsiveness and security across devices and browsers; collaborating with design, product and QA teams.',
    'briefcase', 0, true
  from sec
  where not exists (
    select 1 from items i where i.section_id = sec.id and i.title = 'Software Engineer' and i.body like 'Consulenza Creativa%'
  )
  returning id, section_id
)
update items set position = position + 1
where section_id in (select section_id from ins) and id not in (select id from ins);
