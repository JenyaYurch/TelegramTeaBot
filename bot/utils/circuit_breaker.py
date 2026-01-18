"""
Circuit Breaker pattern implementation for TeaBot.
Prevents cascading failures by failing fast when a service is down.
"""

import time
import asyncio
import logging
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, List, Optional

logger = logging.getLogger(__name__)


class CircuitState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"       # Normal operation, requests pass through
    OPEN = "open"           # Failing fast, using fallback immediately
    HALF_OPEN = "half_open" # Testing if service recovered


@dataclass
class CircuitBreakerConfig:
    """Configuration for circuit breaker."""
    failure_threshold: int = 5       # Failures before opening
    success_threshold: int = 2       # Successes to close from half-open
    timeout_seconds: float = 30.0    # Time before trying again
    window_seconds: float = 60.0     # Window for counting failures


class CircuitBreaker:
    """
    Circuit breaker for external API calls.
    
    Prevents cascading failures by failing fast when service is down,
    then periodically testing for recovery.
    
    States:
        CLOSED: Normal operation, requests go through
        OPEN: Service down, immediately return fallback
        HALF_OPEN: Testing recovery with limited requests
    
    Usage:
        breaker = CircuitBreaker("databricks")
        
        result = await breaker.call(
            func=api_call,
            fallback=lambda: cached_result,
            arg1, arg2
        )
    """
    
    def __init__(
        self,
        name: str,
        config: CircuitBreakerConfig = None
    ):
        self.name = name
        self.config = config or CircuitBreakerConfig()
        
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: Optional[float] = None
        self._opened_at: Optional[float] = None
        self._failure_timestamps: List[float] = []
    
    @property
    def state(self) -> CircuitState:
        """Get current circuit state."""
        return self._state
    
    @property
    def is_open(self) -> bool:
        """Check if circuit is open (failing fast)."""
        return self._state == CircuitState.OPEN
    
    async def call(
        self,
        func: Callable,
        fallback: Callable = None,
        *args,
        **kwargs
    ) -> Any:
        """
        Execute function with circuit breaker protection.
        
        Args:
            func: Async function to call
            fallback: Fallback function if circuit is open or call fails
            *args, **kwargs: Arguments for func
            
        Returns:
            Result from func or fallback
            
        Raises:
            Exception from func if no fallback and call fails
        """
        # Check if we should transition from OPEN to HALF_OPEN
        self._check_recovery()
        
        # If OPEN, use fallback immediately
        if self._state == CircuitState.OPEN:
            logger.warning(f"Circuit '{self.name}' is OPEN, using fallback")
            if fallback:
                return await self._call_fallback(fallback)
            raise CircuitOpenError(self.name)
        
        # Try the call
        try:
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            
            self._record_success()
            return result
            
        except Exception as e:
            self._record_failure()
            logger.warning(
                f"Circuit '{self.name}' recorded failure: {type(e).__name__}"
            )
            
            if fallback:
                return await self._call_fallback(fallback)
            raise
    
    async def _call_fallback(self, fallback: Callable) -> Any:
        """Call fallback function."""
        if asyncio.iscoroutinefunction(fallback):
            return await fallback()
        return fallback()
    
    def _check_recovery(self) -> None:
        """Check if circuit should transition from OPEN to HALF_OPEN."""
        if self._state != CircuitState.OPEN:
            return
        
        if self._opened_at is None:
            return
        
        now = time.time()
        time_since_open = now - self._opened_at
        
        if time_since_open >= self.config.timeout_seconds:
            logger.info(f"Circuit '{self.name}' transitioning to HALF_OPEN")
            self._state = CircuitState.HALF_OPEN
            self._success_count = 0
    
    def _record_success(self) -> None:
        """Record a successful call."""
        if self._state == CircuitState.HALF_OPEN:
            self._success_count += 1
            
            if self._success_count >= self.config.success_threshold:
                logger.info(f"Circuit '{self.name}' closing (recovered)")
                self._state = CircuitState.CLOSED
                self._failure_count = 0
                self._failure_timestamps = []
                self._opened_at = None
        
        elif self._state == CircuitState.CLOSED:
            # Reset failure count on success
            self._failure_count = 0
    
    def _record_failure(self) -> None:
        """Record a failed call."""
        now = time.time()
        
        if self._state == CircuitState.HALF_OPEN:
            # Any failure in half-open goes back to open
            logger.warning(f"Circuit '{self.name}' reopening (recovery failed)")
            self._state = CircuitState.OPEN
            self._opened_at = now
            return
        
        if self._state == CircuitState.CLOSED:
            # Clean old failures outside window
            window_start = now - self.config.window_seconds
            self._failure_timestamps = [
                ts for ts in self._failure_timestamps if ts > window_start
            ]
            
            # Record this failure
            self._failure_timestamps.append(now)
            self._failure_count = len(self._failure_timestamps)
            self._last_failure_time = now
            
            # Check if we should open
            if self._failure_count >= self.config.failure_threshold:
                logger.warning(
                    f"Circuit '{self.name}' opening "
                    f"({self._failure_count} failures in {self.config.window_seconds}s)"
                )
                self._state = CircuitState.OPEN
                self._opened_at = now
    
    def get_stats(self) -> dict:
        """Get circuit breaker statistics."""
        return {
            "name": self.name,
            "state": self._state.value,
            "failure_count": self._failure_count,
            "success_count": self._success_count,
            "last_failure": self._last_failure_time,
            "opened_at": self._opened_at,
            "config": {
                "failure_threshold": self.config.failure_threshold,
                "success_threshold": self.config.success_threshold,
                "timeout_seconds": self.config.timeout_seconds,
                "window_seconds": self.config.window_seconds
            }
        }
    
    def reset(self) -> None:
        """Manually reset circuit to CLOSED state."""
        logger.info(f"Circuit '{self.name}' manually reset to CLOSED")
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._failure_timestamps = []
        self._opened_at = None


class CircuitOpenError(Exception):
    """Raised when circuit is open and no fallback provided."""
    
    def __init__(self, circuit_name: str):
        self.circuit_name = circuit_name
        super().__init__(f"Circuit '{circuit_name}' is open")


# Pre-configured circuit breakers for different services
def create_embedding_breaker() -> CircuitBreaker:
    """Create circuit breaker for embedding service."""
    return CircuitBreaker(
        "embedding",
        CircuitBreakerConfig(
            failure_threshold=3,
            timeout_seconds=30,
            window_seconds=60
        )
    )


def create_vector_search_breaker() -> CircuitBreaker:
    """Create circuit breaker for vector search."""
    return CircuitBreaker(
        "vector_search",
        CircuitBreakerConfig(
            failure_threshold=3,
            timeout_seconds=30,
            window_seconds=60
        )
    )


def create_llm_breaker() -> CircuitBreaker:
    """Create circuit breaker for LLM service."""
    return CircuitBreaker(
        "llm",
        CircuitBreakerConfig(
            failure_threshold=5,      # LLM can be flaky
            timeout_seconds=60,       # Longer recovery time
            window_seconds=120
        )
    )


def create_sql_breaker() -> CircuitBreaker:
    """Create circuit breaker for SQL queries."""
    return CircuitBreaker(
        "sql",
        CircuitBreakerConfig(
            failure_threshold=3,
            timeout_seconds=30,
            window_seconds=60
        )
    )
