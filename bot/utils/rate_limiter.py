"""
Rate limiter for TeaBot.
Prevents abuse by limiting requests per user.
"""

import time
from collections import defaultdict
from typing import Optional, Tuple


class RateLimiter:
    """
    Simple in-memory rate limiter per user.
    
    Tracks requests per minute and per hour to prevent abuse.
    """
    
    def __init__(
        self,
        requests_per_minute: int = 10,
        requests_per_hour: int = 100
    ):
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        
        # user_id -> list of timestamps
        self._requests: dict = defaultdict(list)
    
    def is_allowed(self, user_id: str) -> Tuple[bool, Optional[str]]:
        """
        Check if user is allowed to make a request.
        
        Args:
            user_id: User identifier (Telegram ID)
            
        Returns:
            Tuple of (is_allowed, error_message)
        """
        now = time.time()
        user_id = str(user_id)
        
        # Clean old requests
        self._cleanup(user_id, now)
        
        user_requests = self._requests[user_id]
        
        # Check per-minute limit
        minute_ago = now - 60
        requests_last_minute = sum(1 for ts in user_requests if ts > minute_ago)
        
        if requests_last_minute >= self.requests_per_minute:
            wait_time = int(60 - (now - min(ts for ts in user_requests if ts > minute_ago)))
            return False, f"Слишком много запросов. Подождите {wait_time} сек."
        
        # Check per-hour limit
        hour_ago = now - 3600
        requests_last_hour = sum(1 for ts in user_requests if ts > hour_ago)
        
        if requests_last_hour >= self.requests_per_hour:
            wait_time = int((3600 - (now - min(ts for ts in user_requests if ts > hour_ago))) / 60)
            return False, f"Превышен лимит запросов. Подождите {wait_time} мин."
        
        # Record this request
        user_requests.append(now)
        
        return True, None
    
    def _cleanup(self, user_id: str, now: float) -> None:
        """Remove requests older than 1 hour."""
        hour_ago = now - 3600
        self._requests[user_id] = [
            ts for ts in self._requests[user_id] if ts > hour_ago
        ]
    
    def get_remaining(self, user_id: str) -> dict:
        """
        Get remaining requests for user.
        
        Returns:
            Dict with remaining requests info
        """
        now = time.time()
        user_id = str(user_id)
        
        self._cleanup(user_id, now)
        user_requests = self._requests[user_id]
        
        minute_ago = now - 60
        hour_ago = now - 3600
        
        requests_last_minute = sum(1 for ts in user_requests if ts > minute_ago)
        requests_last_hour = sum(1 for ts in user_requests if ts > hour_ago)
        
        return {
            "per_minute": {
                "remaining": max(0, self.requests_per_minute - requests_last_minute),
                "limit": self.requests_per_minute
            },
            "per_hour": {
                "remaining": max(0, self.requests_per_hour - requests_last_hour),
                "limit": self.requests_per_hour
            }
        }
    
    def reset(self, user_id: str) -> None:
        """Reset rate limit for a user (admin only)."""
        user_id = str(user_id)
        if user_id in self._requests:
            del self._requests[user_id]


# Global instance
rate_limiter = RateLimiter(requests_per_minute=10, requests_per_hour=100)
