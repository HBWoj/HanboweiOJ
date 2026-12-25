"""Enforce package attribution for every newly inserted lesson-hour ledger row.

Revision ID: 0020_lesson_hour_allocation_guards
Revises: 0019_backfill_lesson_hour_grants
"""

from alembic import op

revision = "0020_lesson_hour_allocation_guards"
down_revision = "0019_backfill_lesson_hour_grants"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        CREATE FUNCTION assert_lesson_hour_ledger_allocation(target_ledger_id uuid)
        RETURNS void AS $$
        DECLARE
            expected_delta integer;
            allocated_delta bigint;
            allocation_count bigint;
            account_match boolean;
        BEGIN
            SELECT
                ledger.delta_units,
                COALESCE(SUM(allocation.delta_units), 0),
                COUNT(allocation.id),
                COALESCE(BOOL_AND(package.account_id = ledger.account_id), TRUE)
            INTO
                expected_delta,
                allocated_delta,
                allocation_count,
                account_match
            FROM lesson_hour_ledger AS ledger
            LEFT JOIN lesson_hour_ledger_allocations AS allocation
              ON allocation.ledger_id = ledger.id
            LEFT JOIN lesson_hour_packages AS package
              ON package.id = allocation.package_id
            WHERE ledger.id = target_ledger_id
            GROUP BY ledger.id;

            IF NOT FOUND THEN
                RAISE EXCEPTION 'lesson-hour ledger row % does not exist', target_ledger_id
                    USING ERRCODE = '23503';
            END IF;

            IF allocation_count = 0
               OR allocated_delta <> expected_delta
               OR NOT account_match THEN
                RAISE EXCEPTION
                    'lesson-hour ledger allocation mismatch for ledger %',
                    target_ledger_id
                    USING ERRCODE = '23514';
            END IF;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE FUNCTION validate_lesson_hour_ledger_insert()
        RETURNS trigger AS $$
        BEGIN
            PERFORM assert_lesson_hour_ledger_allocation(NEW.id);
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE FUNCTION validate_lesson_hour_allocation_insert()
        RETURNS trigger AS $$
        BEGIN
            PERFORM assert_lesson_hour_ledger_allocation(NEW.ledger_id);
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_lesson_hour_ledger_requires_allocations
        AFTER INSERT ON lesson_hour_ledger
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION validate_lesson_hour_ledger_insert()
        """
    )
    op.execute(
        """
        CREATE CONSTRAINT TRIGGER trg_lesson_hour_allocation_matches_ledger
        AFTER INSERT ON lesson_hour_ledger_allocations
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION validate_lesson_hour_allocation_insert()
        """
    )


def downgrade() -> None:
    op.execute(
        "DROP TRIGGER IF EXISTS trg_lesson_hour_allocation_matches_ledger "
        "ON lesson_hour_ledger_allocations"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS trg_lesson_hour_ledger_requires_allocations "
        "ON lesson_hour_ledger"
    )
    op.execute("DROP FUNCTION IF EXISTS validate_lesson_hour_allocation_insert()")
    op.execute("DROP FUNCTION IF EXISTS validate_lesson_hour_ledger_insert()")
    op.execute("DROP FUNCTION IF EXISTS assert_lesson_hour_ledger_allocation(uuid)")
