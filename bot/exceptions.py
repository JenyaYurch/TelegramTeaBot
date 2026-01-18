"""
Custom exceptions for TeaBot.
"""


class TeaBotError(Exception):
    """Base exception for TeaBot."""
    
    def __init__(self, message: str, user_message: str = None):
        super().__init__(message)
        self.user_message = user_message or "Произошла ошибка. Попробуйте позже."


class DatabricksError(TeaBotError):
    """Databricks API errors."""
    pass


class DatabricksTimeoutError(DatabricksError):
    """Databricks request timeout - triggers fallback."""
    
    def __init__(self, message: str = "Databricks timeout"):
        super().__init__(
            message,
            user_message="Сервис временно недоступен. Использую кэш."
        )


class DatabricksRateLimitError(DatabricksError):
    """Databricks rate limit exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(
            message,
            user_message="Превышен лимит запросов. Попробуйте через минуту."
        )


class ValidationError(TeaBotError):
    """Input validation errors."""
    pass


class SearchError(TeaBotError):
    """Search-related errors."""
    pass


class LLMError(TeaBotError):
    """LLM generation errors."""
    
    def __init__(self, message: str = "LLM error"):
        super().__init__(
            message,
            user_message="Не удалось сгенерировать рекомендацию."
        )


class CircuitOpenError(TeaBotError):
    """Circuit breaker is open."""
    
    def __init__(self, circuit_name: str):
        super().__init__(
            f"Circuit '{circuit_name}' is open",
            user_message="Сервис временно недоступен. Попробуйте позже."
        )
