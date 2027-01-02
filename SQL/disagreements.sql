SELECT COALESCE(m.posting_id, a.posting_id) AS posting_id,
       COALESCE(m.skill, a.skill) AS skill,
       m.need AS my_need,
       a.need AS ai_need,
       CASE WHEN a.skill IS NULL THEN 'missed'
            WHEN m.skill IS NULL THEN 'extra'
            ELSE 'need' END AS type
FROM (SELECT * FROM posting_skills WHERE source = 'me') AS m
FULL OUTER JOIN
     (SELECT * FROM posting_skills WHERE source = 'ai') AS a
     ON m.posting_id = a.posting_id AND m.skill = a.skill
WHERE (m.posting_id <= 10 OR a.posting_id <= 10)
    AND (m.skill IS NULL OR a.skill IS NULL OR m.need != a.need)
ORDER BY type, skill;