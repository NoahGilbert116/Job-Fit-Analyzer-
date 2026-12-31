SELECT p.company, p.title,
       ROUND(100.0 * SUM(w * s.my_level / 3) / SUM(w)) AS fit
FROM (SELECT *, CASE need WHEN 'required' THEN 2 ELSE 1 END AS w
      FROM posting_skills WHERE source = 'ai') ps
JOIN skills s USING (skill)
JOIN postings p USING (posting_id)
GROUP BY p.posting_id
ORDER BY fit DESC;
