-- Macro Desk schema, Stage 1 plus step 2 publication-date fields (P-1).

CREATE TABLE IF NOT EXISTS source (
  source_id TEXT PRIMARY KEY, name TEXT, base_url TEXT, policy TEXT,
  terms_url TEXT, terms_inherited_from TEXT, attribution TEXT, rate_limit_note TEXT
);

CREATE TABLE IF NOT EXISTS series (
  series_id TEXT PRIMARY KEY, title TEXT, source TEXT, source_series_id TEXT,
  units TEXT, freq TEXT, seasonal_adj TEXT, channel TEXT, board_tile TEXT,
  vintage_mode TEXT, vintage_source TEXT, revision_class TEXT, publication_source TEXT,
  redistributable INTEGER DEFAULT 0, allow_gaps INTEGER DEFAULT 0, check_kind TEXT,
  plausible_ratio REAL, ratio_floor REAL, allow_level_shift TEXT, license TEXT,
  breaks TEXT, notes TEXT, role TEXT, policy TEXT, store TEXT, adapter TEXT
);

CREATE TABLE IF NOT EXISTS series_route (
  series_id TEXT, source TEXT, role TEXT, priority INTEGER, note TEXT,
  PRIMARY KEY (series_id, source, role)
);

CREATE TABLE IF NOT EXISTS snapshot (
  snapshot_id TEXT PRIMARY KEY, content_sha256 TEXT, source TEXT, endpoint TEXT,
  url_redacted TEXT, request_fingerprint TEXT, request_params TEXT, fetched_at TEXT,
  http_status INTEGER, attempts INTEGER, content_type TEXT, bytes INTEGER,
  vintage_date TEXT, parser_version TEXT
);

CREATE TABLE IF NOT EXISTS observation (
  series_id TEXT, obs_date TEXT, published_at TEXT, value REAL, value_status TEXT,
  footnote TEXT, origin TEXT, snapshot_id TEXT, run_id TEXT, retrieved_at TEXT,
  transform_id TEXT, published_basis TEXT NOT NULL DEFAULT 'assumed', period_end TEXT,
  PRIMARY KEY (series_id, obs_date, published_at, origin, transform_id)
);
CREATE INDEX IF NOT EXISTS ix_obs_series ON observation(series_id, obs_date);

-- Agency release dates. Key: source, release_name, period_end (P-1, step 2).
CREATE TABLE IF NOT EXISTS release_calendar (
  source TEXT, release_name TEXT, period_end TEXT, released_at TEXT, basis TEXT,
  source_url TEXT,
  PRIMARY KEY (source, release_name, period_end)
);

CREATE TABLE IF NOT EXISTS run (
  run_id TEXT PRIMARY KEY, node_key TEXT, started_at TEXT, status TEXT,
  input_hashes TEXT, output_hash TEXT, code_version TEXT, row_count INTEGER, error TEXT
);

CREATE TABLE IF NOT EXISTS ingest_overrides (
  stage TEXT, series_id TEXT, obs_date TEXT, metric TEXT, scale REAL, reason TEXT
);

CREATE TABLE IF NOT EXISTS fetch_budget (
  source TEXT, window_start TEXT, queries_used INTEGER, queries_limit INTEGER, note TEXT
);

CREATE TABLE IF NOT EXISTS state_rule (
  rule_id TEXT, version TEXT, definition_sha256 TEXT, state_kind TEXT, inputs TEXT,
  formula TEXT, thresholds TEXT, window TEXT, label_map TEXT, model_ref TEXT,
  effective_from TEXT, notes TEXT,
  PRIMARY KEY (rule_id, version)
);

-- Append-only: a re-run writes new rows for its trial_id, never edits old rows (D-072).
CREATE TABLE IF NOT EXISTS state_record (
  rule_id TEXT, rule_version TEXT, entity TEXT, as_of TEXT, data_cutoff TEXT,
  computed_at TEXT, record_kind TEXT, label TEXT, inputs_hash TEXT,
  evidence TEXT, rule_sha256 TEXT, trial_id TEXT NOT NULL DEFAULT '',
  PRIMARY KEY (rule_id, rule_version, entity, as_of, trial_id)
);

-- The newest trial's official monthly record for each rule and as_of.
CREATE VIEW IF NOT EXISTS v_state_current AS
SELECT s.* FROM state_record s
WHERE s.record_kind='rule' AND s.trial_id = (
  SELECT s2.trial_id FROM state_record s2
  WHERE s2.rule_id=s.rule_id AND s2.rule_version=s.rule_version AND s2.entity=s.entity
    AND s2.as_of=s.as_of AND s2.record_kind='rule'
  ORDER BY (s2.trial_id=''), s2.trial_id DESC, s2.computed_at DESC LIMIT 1
);

CREATE TABLE IF NOT EXISTS rule_trial (
  trial_id TEXT PRIMARY KEY, family TEXT, target TEXT, rule_id TEXT, rule_version TEXT,
  config_sha256 TEXT, hypothesis TEXT, sample_start TEXT, sample_end TEXT,
  vintage_policy TEXT, break_policy TEXT, embargo_months INTEGER, metrics_json TEXT,
  outcome TEXT, notes TEXT, created_at TEXT,
  input_fingerprint TEXT, supersedes TEXT
);

CREATE TABLE IF NOT EXISTS causal_node (
  node_id TEXT PRIMARY KEY, kind TEXT, title TEXT, country TEXT
);

CREATE TABLE IF NOT EXISTS causal_edge (
  edge_id TEXT PRIMARY KEY, src TEXT, dst TEXT, edge_type TEXT, sign TEXT,
  lag_value REAL, lag_unit TEXT, confidence TEXT, mechanism TEXT, evidence_refs TEXT,
  claim_ref TEXT, trial_id TEXT, promoted_at TEXT, promotion_ref TEXT,
  demotion_note TEXT, valid_from TEXT, valid_to TEXT, created_by TEXT
);

CREATE VIEW IF NOT EXISTS v_latest AS
  SELECT o.series_id, o.obs_date, o.published_at, o.value, o.value_status, o.origin
  FROM observation o
  JOIN (SELECT series_id, MAX(obs_date) AS d FROM observation GROUP BY series_id) m
    ON m.series_id = o.series_id AND m.d = o.obs_date
  WHERE o.published_at = (SELECT MAX(published_at) FROM observation o2
                          WHERE o2.series_id = o.series_id AND o2.obs_date = o.obs_date);

CREATE VIEW IF NOT EXISTS v_revision AS
  SELECT series_id, obs_date, published_at, value, value_status, origin FROM observation;

-- Treasury auction results (rate complex supply and demand leg, docs/13). One row per auction.
CREATE TABLE IF NOT EXISTS auction (
  auction_date TEXT, security_type TEXT, security_term TEXT,
  high_yield REAL, bid_to_cover REAL, offering_amt REAL, total_accepted REAL,
  dealer_share REAL, indirect_share REAL, reopening TEXT, source_url TEXT, fetched_at TEXT,
  is_inflation_protected INTEGER DEFAULT 0, is_floating INTEGER DEFAULT 0,
  auction_group TEXT DEFAULT 'Nominal',
  PRIMARY KEY (auction_date, security_type, security_term)
);
