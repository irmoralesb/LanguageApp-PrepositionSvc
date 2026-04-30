from abc import ABC, abstractmethod

from domain.entities.exercise_model import ExercisePrompt, ExerciseEvaluation
from domain.entities.multiple_prepositions_exercise_model import (
    MultiplePrepositionsExercisePrompt,
    MultiplePrepositionsEvaluation,
)


class LLMProviderInterface(ABC):

    @abstractmethod
    async def generate_exercise(
        self,
        practice_term: str,
        term_type: str,
        definition: str,
        native_language: str,
        target_language: str,
        situation: str | None = None,
    ) -> ExercisePrompt:
        """Generate an exercise scenario, native sentence, and target-language example."""
        ...

    @abstractmethod
    async def evaluate_answer(
        self,
        practice_term: str,
        term_type: str,
        target_language: str,
        sentence_target: str,
        user_answer: str,
    ) -> ExerciseEvaluation:
        """Evaluate the user's written answer against the expected usage."""
        ...

    @abstractmethod
    async def generate_multiple_prepositions_exercise(
        self,
        practice_terms: list[str],
        native_language: str,
        target_language: str,
    ) -> MultiplePrepositionsExercisePrompt:
        """Generate a native-language sentence whose translation requires using
        all provided prepositions (>=2), plus a reference target-language sentence."""
        ...

    @abstractmethod
    async def evaluate_multiple_prepositions(
        self,
        practice_terms: list[str],
        target_language: str,
        sentence_native: str,
        sentence_target: str,
        user_answer: str,
        attempt_number: int,
    ) -> MultiplePrepositionsEvaluation:
        """Evaluate the user's translation, focusing primarily on correct preposition usage.

        IMPORTANT: the LLM must NOT include the correct sentence in `feedback`. The
        application service controls whether to reveal `correct_sentence_target` to
        the client based on attempt_number.
        """
        ...
