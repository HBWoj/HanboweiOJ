-- Run once as a database administrator after application migrations have
-- created the judge tables. This script targets the default database "hanbowei".
-- If POSTGRES_DB differs, update the GRANT CONNECT target and psql database.
--
-- psql -U <database-admin> -d postgres -f judge/sql/judge_worker_role.sql
-- The \password command prompts for a password without putting it in shell history.

CREATE ROLE hanbowei_judge_worker
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT;

\password hanbowei_judge_worker

GRANT CONNECT ON DATABASE hanbowei TO hanbowei_judge_worker;

\connect hanbowei

GRANT USAGE ON SCHEMA public TO hanbowei_judge_worker;

-- Queue ownership and lease state: only worker-mutated columns are writable.
GRANT SELECT ON TABLE judge_jobs TO hanbowei_judge_worker;
GRANT UPDATE (
    status,
    attempts,
    available_at,
    locked_at,
    claim_token,
    completed_at,
    last_error,
    updated_at
) ON TABLE judge_jobs TO hanbowei_judge_worker;

-- The worker reads source snapshots and updates only verdict/result columns.
GRANT SELECT ON TABLE submissions TO hanbowei_judge_worker;
GRANT UPDATE (
    status,
    score,
    time_used_ms,
    memory_used_kb,
    public_message,
    judged_at
) ON TABLE submissions TO hanbowei_judge_worker;

-- Read only immutable problem limits and approved package metadata.
GRANT SELECT ON TABLE problem_versions, test_packages, contest_problems
    TO hanbowei_judge_worker;

-- Per-test outcomes are append-only from the worker's perspective.
GRANT INSERT ON TABLE submission_test_results TO hanbowei_judge_worker;
