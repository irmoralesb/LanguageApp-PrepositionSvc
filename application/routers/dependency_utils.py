from typing import Annotated, AsyncIterator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.settings import app_settings
from infrastructure.databases.database import get_monitored_db_session
from infrastructure.repositories.language_repository import LanguageRepository
from infrastructure.repositories.practice_term_repository import PracticeTermRepository
from infrastructure.repositories.user_profile_repository import UserProfileRepository
from infrastructure.repositories.exercise_repository import ExerciseRepository
from infrastructure.repositories.multiple_prepositions_exercise_repository import (
    MultiplePrepositionsExerciseRepository,
)
from application.services.token_service import TokenService
from application.services.authorization_service import AuthorizationService
from application.services.practice_term_catalog_service import PracticeTermCatalogService
from application.services.user_profile_service import UserProfileService
from application.services.exercise_service import ExerciseService
from application.services.multiple_prepositions_exercise_service import (
    MultiplePrepositionsExerciseService,
)
from application.services.prompt_token_service import PromptTokenService
from domain.entities.token_claims import UserClaims
from domain.exceptions.auth_errors import MissingRoleError
from domain.interfaces.llm_provider import LLMProviderInterface
from infrastructure.observability.security_logger import (
    log_authentication_success,
    log_authentication_failure,
    log_role_check_granted,
    log_role_check_denied,
)


async def get_db_session() -> AsyncIterator[AsyncSession]:
    async with get_monitored_db_session() as db:
        yield db


def get_language_repository(db: Annotated[AsyncSession, Depends(get_db_session)]) -> LanguageRepository:
    return LanguageRepository(db)


def get_practice_term_repository(db: Annotated[AsyncSession, Depends(get_db_session)]) -> PracticeTermRepository:
    return PracticeTermRepository(db)


def get_user_profile_repository(db: Annotated[AsyncSession, Depends(get_db_session)]) -> UserProfileRepository:
    return UserProfileRepository(db)


def get_exercise_repository(db: Annotated[AsyncSession, Depends(get_db_session)]) -> ExerciseRepository:
    return ExerciseRepository(db)


def get_multiple_prepositions_exercise_repository(
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> MultiplePrepositionsExerciseRepository:
    return MultiplePrepositionsExerciseRepository(db)


def get_prompt_token_service() -> PromptTokenService:
    return PromptTokenService(secret_key=app_settings.secret_token_key)


def get_llm_provider() -> LLMProviderInterface:
    from infrastructure.llm.langchain_provider import LangChainProvider
    return LangChainProvider(
        provider=app_settings.llm_provider,
        api_key=app_settings.llm_api_key,
        model=app_settings.llm_model,
        max_tokens=app_settings.llm_max_tokens,
        temperature=app_settings.llm_temperature,
    )


def get_practice_term_catalog_service(
    repo: Annotated[PracticeTermRepository, Depends(get_practice_term_repository)],
) -> PracticeTermCatalogService:
    return PracticeTermCatalogService(repo)


def get_user_profile_service(
    profile_repo: Annotated[UserProfileRepository, Depends(get_user_profile_repository)],
    language_repo: Annotated[LanguageRepository, Depends(get_language_repository)],
) -> UserProfileService:
    return UserProfileService(profile_repo, language_repo)


def get_exercise_service(
    exercise_repo: Annotated[ExerciseRepository, Depends(get_exercise_repository)],
    term_repo: Annotated[PracticeTermRepository, Depends(get_practice_term_repository)],
    profile_repo: Annotated[UserProfileRepository, Depends(get_user_profile_repository)],
    language_repo: Annotated[LanguageRepository, Depends(get_language_repository)],
    llm: Annotated[LLMProviderInterface, Depends(get_llm_provider)],
) -> ExerciseService:
    return ExerciseService(exercise_repo, term_repo, profile_repo, language_repo, llm)


def get_multiple_prepositions_exercise_service(
    exercise_repo: Annotated[
        MultiplePrepositionsExerciseRepository,
        Depends(get_multiple_prepositions_exercise_repository),
    ],
    term_repo: Annotated[PracticeTermRepository, Depends(get_practice_term_repository)],
    profile_repo: Annotated[UserProfileRepository, Depends(get_user_profile_repository)],
    language_repo: Annotated[LanguageRepository, Depends(get_language_repository)],
    llm: Annotated[LLMProviderInterface, Depends(get_llm_provider)],
    prompt_token_svc: Annotated[PromptTokenService, Depends(get_prompt_token_service)],
) -> MultiplePrepositionsExerciseService:
    return MultiplePrepositionsExerciseService(
        exercise_repo, term_repo, profile_repo, language_repo, llm, prompt_token_svc,
    )


def get_token_service() -> TokenService:
    return TokenService(
        app_settings.secret_token_key,
        app_settings.auth_algorithm,
    )


def get_authorization_service() -> AuthorizationService:
    return AuthorizationService()


oauth_bearer = OAuth2PasswordBearer(tokenUrl=app_settings.token_url)


async def get_authenticated_user(
    token: Annotated[str, Depends(oauth_bearer)],
    token_svc: Annotated[TokenService, Depends(get_token_service)],
) -> UserClaims:
    try:
        claims = token_svc.decode_token(token)
        log_authentication_success(claims.user_id, claims.email)
        return claims
    except Exception:
        log_authentication_failure("Invalid or expired token")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )


def require_role(role_name: str):
    async def role_checker(
            current_user: CurrentUserDep,
            authz_svc: AuthzSvcDep,
    ) -> bool:
        try:
            has_role = authz_svc.check_role(current_user, role_name)
            if has_role:
                log_role_check_granted(current_user.user_id, role_name)
                return True
        except MissingRoleError:
            log_role_check_denied(current_user.user_id, role_name)
            raise
        return False
    return role_checker


LanguageRepoDep = Annotated[LanguageRepository, Depends(get_language_repository)]
PracticeTermSvcDep = Annotated[PracticeTermCatalogService, Depends(get_practice_term_catalog_service)]
UserProfileSvcDep = Annotated[UserProfileService, Depends(get_user_profile_service)]
ExerciseSvcDep = Annotated[ExerciseService, Depends(get_exercise_service)]
MultiplePrepositionsExerciseSvcDep = Annotated[
    MultiplePrepositionsExerciseService,
    Depends(get_multiple_prepositions_exercise_service),
]
TokenSvcDep = Annotated[TokenService, Depends(get_token_service)]
CurrentUserDep = Annotated[UserClaims, Depends(get_authenticated_user)]
AuthzSvcDep = Annotated[AuthorizationService, Depends(get_authorization_service)]
