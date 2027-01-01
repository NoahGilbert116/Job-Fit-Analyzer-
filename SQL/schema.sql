CREATE TABLE postings (
  posting_id INTEGER PRIMARY KEY,
  company TEXT NOT NULL,
  title TEXT NOT NULL,
  url TEXT UNIQUE,
  job_family TEXT,
  min_years INTEGER,
  pay_low INTEGER,
  pay_high INTEGER,
  split TEXT CHECK (split IN ('tune', 'test', 'new')),
  entry_level INTEGER CHECK (entry_level IN (0, 1))
);
CREATE TABLE skills (
  skill TEXT PRIMARY KEY,
  my_level REAL NOT NULL CHECK (my_level BETWEEN 0 AND 3)
);
CREATE TABLE posting_skills (
  posting_id INTEGER REFERENCES postings,
  skill TEXT REFERENCES skills,
  source TEXT CHECK (source IN ('me', 'ai', 'keyword')),
  need TEXT CHECK (need IN ('required', 'preferred')),
  PRIMARY KEY (posting_id, skill, source)
);
