import logging
from typing import List, Optional

from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage

from domain.entities.exercise_model import ExercisePrompt, ExerciseEvaluation
from domain.entities.multiple_prepositions_exercise_model import (
    MultiplePrepositionsExercisePrompt,
    MultiplePrepositionsEvaluation,
)
from domain.exceptions.exercise_errors import LLMProviderError
from domain.interfaces.llm_provider import LLMProviderInterface
from infrastructure.llm.prompts import (
    EXERCISE_GENERATION_SYSTEM,
    EXERCISE_EVALUATION_SYSTEM,
    MULTIPLE_PREPOSITIONS_GENERATION_SYSTEM,
    MULTIPLE_PREPOSITIONS_EVALUATION_SYSTEM,
    build_exercise_prompt,
    build_evaluation_prompt,
    build_multiple_prepositions_generation_prompt,
    build_multiple_prepositions_evaluation_prompt,
)

logger = logging.getLogger(__name__)


class _ExerciseOutput(BaseModel):
    scenario_native: str
    sentence_native: str
    sentence_target: str


class _EvaluationOutput(BaseModel):
    is_correct: bool
    feedback: str
    correct_example: Optional[str] = None


class _MultiplePrepositionsOutput(BaseModel):
    sentence_native: str
    sentence_target: str
    used_prepositions: List[str] = Field(default_factory=list)


class _PrepositionFeedbackItem(BaseModel):
    preposition: str
    used_correctly: bool
    explanation: str


class _MultiplePrepositionsEvalOutput(BaseModel):
    is_correct: bool
    feedback: str
    preposition_feedback: List[_PrepositionFeedbackItem] = Field(default_factory=list)
    minor_issues: List[str] = Field(default_factory=list)


class LangChainProvider(LLMProviderInterface):
    """
    LLM provider backed by LangChain's init_chat_model.

    Supports any provider that has a langchain-<provider> integration package
    installed (e.g. openai, anthropic, google-genai, mistralai).
    """

    def __init__(
        self,
        provider: str,
        api_key: str,
        model: str,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> None:
        self._provider = provider
        try:
            llm = init_chat_model(
                model=model,
                model_provider=provider,
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=api_key,
            )
        except ImportError as exc:
            raise LLMProviderError(
                provider,
                f"Missing integration package for provider '{provider}'. "
                f"Install 'langchain-{provider}' and add it to requirements.txt. "
                f"Original error: {exc}",
            )

        self._exercise_chain = llm.with_structured_output(_ExerciseOutput)
        self._eval_chain = llm.with_structured_output(_EvaluationOutput)
        self._multi_prep_chain = llm.with_structured_output(_MultiplePrepositionsOutput)
        self._multi_prep_eval_chain = llm.with_structured_output(_MultiplePrepositionsEvalOutput)

    async def generate_exercise(
        self,
        practice_term: str,
        term_type: str,
        definition: str,
        native_language: str,
        target_language: str,
        situation: str | None = None,
    ) -> ExercisePrompt:
        user_msg = build_exercise_prompt(
            practice_term=practice_term,
            term_type=term_type,
            definition=definition,
            native_language=native_language,
            target_language=target_language,
            situation=situation,
        )
        messages = [
            SystemMessage(content=EXERCISE_GENERATION_SYSTEM),
            HumanMessage(content=user_msg),
        ]
        try:
            result: _ExerciseOutput = await self._exercise_chain.ainvoke(messages)
            return ExercisePrompt(
                practice_term_id=None,
                practice_term_text=practice_term,
                term_type=term_type,
                target_language_code="",
                scenario_native=result.scenario_native,
                sentence_native=result.sentence_native,
                sentence_target=result.sentence_target,
            )
        except Exception as exc:
            logger.error(
                "Exercise generation failed (provider=%s): %s",
                self._provider,
                exc,
                exc_info=True,
            )
            raise LLMProviderError(self._provider, str(exc))

    async def evaluate_answer(
        self,
        practice_term: str,
        term_type: str,
        target_language: str,
        sentence_target: str,
        user_answer: str,
    ) -> ExerciseEvaluation:
        user_msg = build_evaluation_prompt(
            practice_term=practice_term,
            term_type=term_type,
            target_language=target_language,
            sentence_target=sentence_target,
            user_answer=user_answer,
        )
        messages = [
            SystemMessage(content=EXERCISE_EVALUATION_SYSTEM),
            HumanMessage(content=user_msg),
        ]
        try:
            result: _EvaluationOutput = await self._eval_chain.ainvoke(messages)
            return ExerciseEvaluation(
                is_correct=result.is_correct,
                feedback=result.feedback,
                correct_example=result.correct_example,
            )
        except Exception as exc:
            logger.error(
                "Answer evaluation failed (provider=%s): %s",
                self._provider,
                exc,
                exc_info=True,
            )
            raise LLMProviderError(self._provider, str(exc))

    async def generate_multiple_prepositions_exercise(
        self,
        practice_terms: list[str],
        native_language: str,
        target_language: str,
    ) -> MultiplePrepositionsExercisePrompt:
        user_msg = build_multiple_prepositions_generation_prompt(
            prepositions=practice_terms,
            native_language=native_language,
            target_language=target_language,
        )
        messages = [
            SystemMessage(content=MULTIPLE_PREPOSITIONS_GENERATION_SYSTEM),
            HumanMessage(content=user_msg),
        ]
        try:
            result: _MultiplePrepositionsOutput = await self._multi_prep_chain.ainvoke(messages)
            return MultiplePrepositionsExercisePrompt(
                practice_term_ids=[],
                practice_term_texts=list(practice_terms),
                target_language_code=target_language,
                sentence_native=result.sentence_native,
                sentence_target=result.sentence_target,
            )
        except Exception as exc:
            logger.error(
                "Multiple-prepositions exercise generation failed (provider=%s): %s",
                self._provider,
                exc,
                exc_info=True,
            )
            raise LLMProviderError(self._provider, str(exc))

    async def evaluate_multiple_prepositions(
        self,
        practice_terms: list[str],
        target_language: str,
        sentence_native: str,
        sentence_target: str,
        user_answer: str,
        attempt_number: int,
    ) -> MultiplePrepositionsEvaluation:
        user_msg = build_multiple_prepositions_evaluation_prompt(
            prepositions=practice_terms,
            native_language_or_source="the learner's native language",
            target_language=target_language,
            sentence_native=sentence_native,
            sentence_target=sentence_target,
            user_answer=user_answer,
        )
        messages = [
            SystemMessage(content=MULTIPLE_PREPOSITIONS_EVALUATION_SYSTEM),
            HumanMessage(content=user_msg),
        ]
        try:
            result: _MultiplePrepositionsEvalOutput = await self._multi_prep_eval_chain.ainvoke(messages)
            return MultiplePrepositionsEvaluation(
                is_correct=result.is_correct,
                feedback=result.feedback,
                preposition_feedback=[item.model_dump() for item in result.preposition_feedback],
                minor_issues=list(result.minor_issues),
                correct_sentence_target=None,
            )
        except Exception as exc:
            logger.error(
                "Multiple-prepositions evaluation failed (provider=%s): %s",
                self._provider,
                exc,
                exc_info=True,
            )
            raise LLMProviderError(self._provider, str(exc))
