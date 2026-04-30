import datetime
import uuid

from sqlalchemy import String, Boolean, ForeignKey, Integer, Text, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER, DATETIME2

from infrastructure.databases.database import Base


class LanguageDataModel(Base):
    __tablename__ = "languages"

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    code: Mapped[str] = mapped_column(String(10), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_target_language: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_native_language: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class PracticeTermDataModel(Base):
    __tablename__ = "practice_terms"
    __table_args__ = (
        UniqueConstraint("term", "term_type", "created_by_user_id", name="uq_term_type_user"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    term: Mapped[str] = mapped_column(String(100), nullable=False)
    term_type: Mapped[str] = mapped_column(String(50), nullable=False)
    definition: Mapped[str] = mapped_column(String(500), nullable=False)
    example_sentence: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    is_catalog: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), nullable=True)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DATETIME2(precision=6), server_default=func.sysutcdatetime(), nullable=False)


class UserProfileDataModel(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), nullable=False, unique=True)
    native_language_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("languages.id"),
        nullable=False,
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DATETIME2(precision=6), server_default=func.sysutcdatetime(), nullable=False)
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DATETIME2(precision=6), server_default=func.sysutcdatetime(), nullable=False)

    native_language = relationship("LanguageDataModel", lazy="joined")
    learning_languages = relationship(
        "UserLearningLanguageDataModel", back_populates="profile", lazy="joined")
    practice_term_selections = relationship(
        "UserPracticeTermSelectionDataModel", back_populates="profile", lazy="selectin")


class UserLearningLanguageDataModel(Base):
    __tablename__ = "user_learning_languages"
    __table_args__ = (
        UniqueConstraint("user_id", "language_id", name="uq_user_learning_language"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("user_profiles.user_id"),
        nullable=False,
    )
    language_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("languages.id"),
        nullable=False,
    )

    profile = relationship("UserProfileDataModel", back_populates="learning_languages")
    language = relationship("LanguageDataModel", lazy="joined")


class UserPracticeTermSelectionDataModel(Base):
    __tablename__ = "user_practice_term_selections"
    __table_args__ = (
        UniqueConstraint("user_id", "practice_term_id", name="uq_user_practice_term"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("user_profiles.user_id"),
        nullable=False,
    )
    practice_term_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("practice_terms.id"),
        nullable=False,
    )
    added_at: Mapped[datetime.datetime] = mapped_column(
        DATETIME2(precision=6), server_default=func.sysutcdatetime(), nullable=False)

    profile = relationship("UserProfileDataModel", back_populates="practice_term_selections")
    practice_term = relationship("PracticeTermDataModel", lazy="joined")


class ExerciseResultDataModel(Base):
    __tablename__ = "exercise_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), nullable=False, index=True)
    practice_term_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("practice_terms.id"),
        nullable=False,
    )
    exercise_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_language_code: Mapped[str] = mapped_column(String(10), nullable=False)
    scenario_native: Mapped[str] = mapped_column(Text, nullable=False)
    sentence_native: Mapped[str] = mapped_column(Text, nullable=False)
    sentence_target: Mapped[str] = mapped_column(Text, nullable=False)
    user_answer: Mapped[str] = mapped_column(Text, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DATETIME2(precision=6), server_default=func.sysutcdatetime(), nullable=False)

    practice_term = relationship("PracticeTermDataModel", lazy="joined")


class MultiplePrepositionsExerciseResultDataModel(Base):
    __tablename__ = "multiple_prepositions_exercise_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), default=uuid.uuid4, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True), nullable=False, index=True)
    target_language_code: Mapped[str] = mapped_column(String(10), nullable=False)
    sentence_native: Mapped[str] = mapped_column(Text, nullable=False)
    sentence_target: Mapped[str] = mapped_column(Text, nullable=False)
    user_answer: Mapped[str] = mapped_column(Text, nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, nullable=False)
    revealed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DATETIME2(precision=6), server_default=func.sysutcdatetime(), nullable=False)

    terms = relationship(
        "MultiplePrepositionsExerciseResultTermDataModel",
        back_populates="result",
        lazy="selectin",
        cascade="all, delete-orphan",
    )


class MultiplePrepositionsExerciseResultTermDataModel(Base):
    __tablename__ = "multiple_prepositions_exercise_result_terms"

    result_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("multiple_prepositions_exercise_results.id", ondelete="CASCADE"),
        primary_key=True,
    )
    practice_term_id: Mapped[uuid.UUID] = mapped_column(
        UNIQUEIDENTIFIER(as_uuid=True),
        ForeignKey("practice_terms.id"),
        primary_key=True,
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    result = relationship(
        "MultiplePrepositionsExerciseResultDataModel", back_populates="terms")
    practice_term = relationship("PracticeTermDataModel", lazy="joined")
