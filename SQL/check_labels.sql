SELECT p.posting_id, COUNT(ps.skill) AS n_labels
FROM postings p
LEFT JOIN posting_skills ps
  ON ps.posting_id = p.posting_id AND ps.source = 'me'
GROUP BY p.posting_id;