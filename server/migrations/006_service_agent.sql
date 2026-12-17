-- Drive Mode was replaced by the service agent. Refresh the default hero / description copy,
-- but only where it still contains the old Drive Mode wording, so custom text is never touched.
update settings
   set value = jsonb_set(value, '{description}', to_jsonb('Ravi Dhiman — full-stack developer, data analyst and AI/ML enthusiast. Explore the portfolio or ask the service agent about his work.'::text))
 where key = 'site' and value->>'description' like '%take the wheel%';

update settings
   set value = jsonb_set(jsonb_set(value, '{lead}', to_jsonb('AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask my agent anything.'::text)), '{cta}', to_jsonb('View my work'::text))
 where key = 'hero' and (value->>'cta' = 'Enter game mode to explore' or value->>'lead' like '%take the wheel%');
