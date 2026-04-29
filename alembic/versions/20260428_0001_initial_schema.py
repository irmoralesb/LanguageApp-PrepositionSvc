"""Initial schema: languages, practice_terms, user_profiles, exercises + seed data

Revision ID: 0001_prepositions
Revises:
Create Date: 2026-04-28
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER, DATETIME2
import uuid

revision = "0001_prepositions"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "languages",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("code", sa.String(10), nullable=False, unique=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("is_target_language", sa.Boolean, nullable=False, server_default=sa.text("0")),
        sa.Column("is_native_language", sa.Boolean, nullable=False, server_default=sa.text("0")),
    )

    op.create_table(
        "practice_terms",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("term", sa.String(100), nullable=False),
        sa.Column("term_type", sa.String(50), nullable=False),
        sa.Column("definition", sa.String(500), nullable=False),
        sa.Column("example_sentence", sa.String(1000), nullable=True),
        sa.Column("is_catalog", sa.Boolean, nullable=False, server_default=sa.text("1")),
        sa.Column("created_by_user_id", UNIQUEIDENTIFIER(as_uuid=True), nullable=True),
        sa.Column("created_at", DATETIME2(precision=6), server_default=sa.text("SYSUTCDATETIME()"), nullable=False),
        sa.UniqueConstraint("term", "term_type", "created_by_user_id", name="uq_term_type_user"),
    )

    op.create_table(
        "user_profiles",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("user_id", UNIQUEIDENTIFIER(as_uuid=True), nullable=False, unique=True),
        sa.Column("native_language_id", UNIQUEIDENTIFIER(as_uuid=True),
                  sa.ForeignKey("languages.id"), nullable=False),
        sa.Column("created_at", DATETIME2(precision=6), server_default=sa.text("SYSUTCDATETIME()"), nullable=False),
        sa.Column("updated_at", DATETIME2(precision=6), server_default=sa.text("SYSUTCDATETIME()"), nullable=False),
    )

    op.create_table(
        "user_learning_languages",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("user_id", UNIQUEIDENTIFIER(as_uuid=True),
                  sa.ForeignKey("user_profiles.user_id"), nullable=False),
        sa.Column("language_id", UNIQUEIDENTIFIER(as_uuid=True),
                  sa.ForeignKey("languages.id"), nullable=False),
        sa.UniqueConstraint("user_id", "language_id", name="uq_user_learning_language"),
    )

    op.create_table(
        "user_practice_term_selections",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("user_id", UNIQUEIDENTIFIER(as_uuid=True),
                  sa.ForeignKey("user_profiles.user_id"), nullable=False),
        sa.Column("practice_term_id", UNIQUEIDENTIFIER(as_uuid=True),
                  sa.ForeignKey("practice_terms.id"), nullable=False),
        sa.Column("added_at", DATETIME2(precision=6), server_default=sa.text("SYSUTCDATETIME()"), nullable=False),
        sa.UniqueConstraint("user_id", "practice_term_id", name="uq_user_practice_term"),
    )

    op.create_table(
        "exercise_results",
        sa.Column("id", UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True),
        sa.Column("user_id", UNIQUEIDENTIFIER(as_uuid=True), nullable=False, index=True),
        sa.Column("practice_term_id", UNIQUEIDENTIFIER(as_uuid=True),
                  sa.ForeignKey("practice_terms.id"), nullable=False),
        sa.Column("exercise_type", sa.String(50), nullable=False),
        sa.Column("target_language_code", sa.String(10), nullable=False),
        sa.Column("scenario_native", sa.Text, nullable=False),
        sa.Column("sentence_native", sa.Text, nullable=False),
        sa.Column("sentence_target", sa.Text, nullable=False),
        sa.Column("user_answer", sa.Text, nullable=False),
        sa.Column("is_correct", sa.Boolean, nullable=False),
        sa.Column("feedback", sa.Text, nullable=False),
        sa.Column("created_at", DATETIME2(precision=6), server_default=sa.text("SYSUTCDATETIME()"), nullable=False),
    )

    _seed_languages()
    _seed_practice_terms()


def downgrade() -> None:
    op.drop_table("exercise_results")
    op.drop_table("user_practice_term_selections")
    op.drop_table("user_learning_languages")
    op.drop_table("user_profiles")
    op.drop_table("practice_terms")
    op.drop_table("languages")


def _seed_languages() -> None:
    languages_table = sa.table(
        "languages",
        sa.column("id", UNIQUEIDENTIFIER),
        sa.column("code", sa.String),
        sa.column("name", sa.String),
        sa.column("is_target_language", sa.Boolean),
        sa.column("is_native_language", sa.Boolean),
    )
    rows = [
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000001"), "code": "en", "name": "English",
         "is_target_language": True, "is_native_language": True},
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000002"), "code": "de", "name": "German",
         "is_target_language": True, "is_native_language": True},
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000003"), "code": "zh", "name": "Mandarin Chinese",
         "is_target_language": False, "is_native_language": True},
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000004"), "code": "es", "name": "Spanish",
         "is_target_language": False, "is_native_language": True},
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000005"), "code": "hi", "name": "Hindi",
         "is_target_language": False, "is_native_language": True},
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000006"), "code": "ar", "name": "Arabic",
         "is_target_language": False, "is_native_language": True},
        {"id": uuid.UUID("a0000001-0000-0000-0000-000000000007"), "code": "bn", "name": "Bengali",
         "is_target_language": False, "is_native_language": True},
    ]
    op.bulk_insert(languages_table, rows)


def _seed_practice_terms() -> None:
    t = sa.table(
        "practice_terms",
        sa.column("id", UNIQUEIDENTIFIER),
        sa.column("term", sa.String),
        sa.column("term_type", sa.String),
        sa.column("definition", sa.String),
        sa.column("example_sentence", sa.String),
        sa.column("is_catalog", sa.Boolean),
        sa.column("created_by_user_id", UNIQUEIDENTIFIER),
    )

    def row(n: int, term: str, term_type: str, definition: str, example: str) -> dict:
        return {
            "id": uuid.UUID(f"c0000001-0000-0000-0000-{n:012d}"),
            "term": term,
            "term_type": term_type,
            "definition": definition,
            "example_sentence": example,
            "is_catalog": True,
            "created_by_user_id": None,
        }

    rows = [
        row(1, "on", "preposition",
            "Used for days, surfaces, and some time expressions (e.g. on Monday, on the table).",
            "The meeting is on Friday."),
        row(2, "in", "preposition",
            "Used for enclosed spaces, months/years, and longer periods (e.g. in the room, in 2026).",
            "She lives in Berlin."),
        row(3, "at", "preposition",
            "Used for specific times and places viewed as points (e.g. at 5 pm, at the station).",
            "We arrived at noon."),
        row(4, "by", "preposition",
            "Often means near, before a deadline, or the agent in passive voice.",
            "Please finish by Tuesday."),
        row(5, "to", "preposition",
            "Often indicates direction, purpose, or a recipient.",
            "I am going to the library."),
    ]
    op.bulk_insert(t, rows)
