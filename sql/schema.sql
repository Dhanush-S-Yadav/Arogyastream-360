CREATE SCHEMA IF NOT EXISTS arogya;
SET search_path TO arogya;
CREATE TABLE IF NOT EXISTS source_events(id text primary key, updated timestamp not null, payload jsonb not null);
CREATE TABLE IF NOT EXISTS mart(kind text, hospital text, department text, day date, records bigint, total double precision, mean double precision, latest timestamp, primary key(kind,hospital,department,day));
CREATE INDEX IF NOT EXISTS mart_site ON mart(hospital,day);
CREATE OR REPLACE VIEW operations AS SELECT hospital,day,sum(records) FILTER (WHERE kind='admission') admissions,sum(records) FILTER (WHERE kind='discharge') discharges,sum(total) FILTER (WHERE kind='billing') billed FROM mart GROUP BY hospital,day;
CREATE TABLE IF NOT EXISTS dimensions(sk bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,id text, kind text, label text, updated timestamp, valid_to timestamp, UNIQUE(id,updated));
CREATE TABLE IF NOT EXISTS facts(id text primary key,kind text,ts timestamp,value double precision,hospital bigint REFERENCES dimensions,patient bigint REFERENCES dimensions,doctor bigint REFERENCES dimensions,department bigint REFERENCES dimensions,bed bigint REFERENCES dimensions,device bigint REFERENCES dimensions,medication bigint REFERENCES dimensions);
