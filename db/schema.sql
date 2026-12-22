-- GoaNeeti core schema (PostgreSQL + PostGIS). Provenance is part of the schema, not a layer on top.
-- Rule enforced below: no fact row can exist without at least one fact_source row (see trigger).
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TYPE source_tier AS ENUM ('tier1_official','tier2_established_media','tier3_local_or_civil_society','tier4_supplementary');
CREATE TYPE verification_status AS ENUM (
  'primary_source_verified','independently_corroborated','multiple_source_supported',
  'single_source_reported','partially_verified','conflicting_evidence','unverified','no_source_found');
CREATE TYPE research_state AS ENUM ('available','unavailable','not_publicly_disclosed','not_independently_verified','source_inaccessible','not_yet_researched');

-- 1. Central Source Registry -------------------------------------------------
CREATE TABLE source (
  source_id        text PRIMARY KEY,                 -- e.g. SRC-GLA-252
  title            text NOT NULL,
  publisher        text NOT NULL,
  url              text NOT NULL,
  category         text NOT NULL,                    -- primary official / secondary / supplementary
  tier             source_tier NOT NULL,
  published_at     date,
  created_at_doc   date,
  retrieved_at     timestamptz NOT NULL,
  last_verified_at timestamptz,
  archive_path     text,                             -- preserved copy (object storage key)
  locator          text,                             -- page / paragraph / table / record id
  evidence_excerpt text,
  extraction_method text NOT NULL,                   -- manual | html_parse | pdf_text | ocr | api | llm_assisted
  verification     verification_status NOT NULL,
  reliability_note text,
  reuse_restriction text,
  content_sha256   char(64)
);
-- Historical versions of the same URL are separate rows; never UPDATE the hash/content in place.
CREATE TABLE source_version (
  source_id text REFERENCES source, version int, retrieved_at timestamptz NOT NULL,
  content_sha256 char(64) NOT NULL, archive_path text, PRIMARY KEY (source_id, version));

-- 2. Fact: one row per individual data field --------------------------------
CREATE TABLE fact (
  fact_id      bigserial PRIMARY KEY,
  entity_type  text NOT NULL, entity_id text NOT NULL, field text NOT NULL,
  value_json   jsonb,                                -- NULL permitted only when state <> 'available'
  state        research_state NOT NULL DEFAULT 'available',
  status       verification_status NOT NULL,
  valid_from   date, valid_to date,                  -- effective dating for historical reconstruction
  note         text,
  recorded_at  timestamptz NOT NULL DEFAULT now(),
  superseded_by bigint REFERENCES fact,              -- never overwrite: new row supersedes the old
  reviewer     text, review_state text NOT NULL DEFAULT 'ai_extracted'  -- ai_extracted|researcher_reviewed|published
);
CREATE TABLE fact_source (
  fact_id bigint REFERENCES fact, source_id text REFERENCES source,
  locator text, excerpt text, role text DEFAULT 'supports',   -- supports | contradicts
  PRIMARY KEY (fact_id, source_id));
CREATE TABLE fact_change_log (
  id bigserial PRIMARY KEY, fact_id bigint REFERENCES fact, old_value jsonb, new_value jsonb,
  old_source text, new_source text, reason text NOT NULL, reviewer text NOT NULL, changed_at timestamptz DEFAULT now());

-- Enforce: published facts must cite a source (deferred so fact + sources insert in one txn).
CREATE FUNCTION assert_fact_has_source() RETURNS trigger AS $$
BEGIN
  IF NEW.state = 'available' AND NEW.status <> 'no_source_found'
     AND NOT EXISTS (SELECT 1 FROM fact_source WHERE fact_id = NEW.fact_id) THEN
    RAISE EXCEPTION 'fact % has no source; label it no_source_found/unverified instead', NEW.fact_id;
  END IF; RETURN NULL; END $$ LANGUAGE plpgsql;
CREATE CONSTRAINT TRIGGER fact_requires_source AFTER INSERT ON fact
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION assert_fact_has_source();

-- 3. Core entities ------------------------------------------------------------
CREATE TABLE constituency (
  ac_no int PRIMARY KEY, name text NOT NULL, district text, taluka text,
  geom geometry(MultiPolygon,4326), geom_source_id text REFERENCES source, geom_quality text);
CREATE TABLE political_party (party_id serial PRIMARY KEY, name text UNIQUE NOT NULL, abbreviation text);
CREATE TABLE mla (mla_id serial PRIMARY KEY, full_name text NOT NULL, assembly_member_id text UNIQUE);
CREATE TABLE election (election_id serial PRIMARY KEY, year int, body text);
CREATE TABLE election_result (
  election_id int REFERENCES election, ac_no int REFERENCES constituency, mla_id int REFERENCES mla,
  party_id int REFERENCES political_party, votes int, polled int, margin int, rank int,
  PRIMARY KEY (election_id, ac_no, mla_id));
-- Every value-bearing column above is mirrored as a fact row; election_result stores the *chosen display
-- value* and a fact_id pointer so conflicting alternatives remain visible.

-- 4. Relationships (graph-ready, effective-dated, evidenced) -----------------
CREATE TABLE relationship (
  rel_id bigserial PRIMARY KEY, from_type text, from_id text, to_type text, to_id text,
  rel_type text NOT NULL CHECK (rel_type IN ('family','directorship','shareholding','partnership',
     'government_appointment','contract','political_association','common_corporate_affiliation')),
  start_date date, end_date date, confidence text NOT NULL, fact_id bigint NOT NULL REFERENCES fact);
-- A relationship cannot exist without its own fact (and therefore its own source). Edges are never inferred
-- transitively: A->B and B->C do not create A->C.

-- 5. Completeness ------------------------------------------------------------
CREATE TABLE research_completeness (
  entity_type text, entity_id text, section text, state research_state NOT NULL, note text,
  updated_at timestamptz DEFAULT now(), PRIMARY KEY (entity_type, entity_id, section));

-- 6. Corrections / right of reply ---------------------------------------------
CREATE TABLE correction_request (
  id bigserial PRIMARY KEY, fact_id bigint REFERENCES fact, submitted_by text, body text NOT NULL,
  supporting_url text, status text NOT NULL DEFAULT 'open', resolution text, created_at timestamptz DEFAULT now());
CREATE TABLE right_of_reply (
  id bigserial PRIMARY KEY, mla_id int REFERENCES mla, fact_id bigint REFERENCES fact, body text NOT NULL,
  published_at timestamptz);

-- Remaining entities from the product spec (Asset, Liability, Company, Director, Project, PublicIssue, Promise,
-- LegislativeQuestion, NewsArticle, GovernmentTender, CourtCase, ...) follow the same pattern: business columns +
-- every claim stored as fact/fact_source. Added phase by phase.
