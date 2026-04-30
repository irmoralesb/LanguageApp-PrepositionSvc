"""Multiple-prepositions exercise: results + result-terms junction

Revision ID: 0002_multiple_prepositions_exercise
Revises: 0001_prepositions
Create Date: 2026-04-29
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER, DATETIME2
import uuid

revision = "0002_multi_preps_exercise"
down_revision = "0001_prepositions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "multiple_prepositions_exercise_results",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("user_id", UNIQUEIDENTIFIER(as_uuid=True), nullable=False),
        sa.Column("target_language_code", sa.String(10), nullable=False),
        sa.Column("sentence_native", sa.Text, nullable=False),
        sa.Column("sentence_target", sa.Text, nullable=False),
        sa.Column("user_answer", sa.Text, nullable=False),
        sa.Column("attempt_number", sa.Integer, nullable=False),
        sa.Column("is_correct", sa.Boolean, nullable=False),
        sa.Column("feedback", sa.Text, nullable=False),
        sa.Column("revealed", sa.Boolean, nullable=False, server_default=sa.text("0")),
        sa.Column(
            "created_at",
            DATETIME2(precision=6),
            server_default=sa.text("SYSUTCDATETIME()"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_multiple_prepositions_results_user_id",
        "multiple_prepositions_exercise_results",
        ["user_id"],
    )

    op.create_table(
        "multiple_prepositions_exercise_result_terms",
        sa.Column(
            "result_id",
            UNIQUEIDENTIFIER(as_uuid=True),
            sa.ForeignKey(
                "multiple_prepositions_exercise_results.id", ondelete="CASCADE"
            ),
            primary_key=True,
        ),
        sa.Column(
            "practice_term_id",
            UNIQUEIDENTIFIER(as_uuid=True),
            sa.ForeignKey("practice_terms.id"),
            primary_key=True,
        ),
        sa.Column("position", sa.Integer, nullable=False, server_default=sa.text("0")),
    )


def downgrade() -> None:
    op.drop_table("multiple_prepositions_exercise_result_terms")
    op.drop_index(
        "ix_multiple_prepositions_results_user_id",
        table_name="multiple_prepositions_exercise_results",
    )
    op.drop_table("multiple_prepositions_exercise_results")
