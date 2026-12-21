-- The service agent was replaced by the robot companion. Refresh the default hero / description copy,
-- but only where it still contains the old service-agent wording, so custom text is never touched.
update settings
   set value = jsonb_set(value, '{description}', to_jsonb('Ravi Dhiman — full-stack developer, data analyst and AI/ML enthusiast. Explore the portfolio or ask his AI companion about his work.'::text))
 where key = 'site' and value->>'description' like '%service agent%';

update settings
   set value = jsonb_set(value, '{lead}', to_jsonb('AI/ML and full-stack developer turning data into products people enjoy using. Explore my work, or ask my companion anything.'::text))
 where key = 'hero' and value->>'lead' like '%ask my agent anything%';
