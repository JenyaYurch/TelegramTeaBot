"""
Security utilities for TeaBot.
Input validation and sanitization.
"""

import re
from typing import Optional, Tuple


class InputValidator:
    """Validate and sanitize user input."""
    
    # Maximum lengths
    MAX_QUERY_LENGTH = 200
    MAX_COMMENT_LENGTH = 500
    MAX_USERNAME_LENGTH = 64
    
    # Minimum lengths
    MIN_QUERY_LENGTH = 2
    
    @staticmethod
    def sanitize_text(text: str, max_length: int = 200) -> str:
        """
        Sanitize text input by removing dangerous characters.
        
        Args:
            text: Raw user input
            max_length: Maximum allowed length
            
        Returns:
            Sanitized text safe for database queries
        """
        if not text:
            return ""
        
        # Truncate to max length
        text = text[:max_length]
        
        # Remove null bytes
        text = text.replace('\x00', '')
        
        # Remove SQL-dangerous patterns
        dangerous_patterns = [
            r'--',           # SQL comment
            r';',            # Statement separator  
            r'\/\*',         # Block comment start
            r'\*\/',         # Block comment end
            r'\\',           # Escape character
            r'\x1a',         # Ctrl+Z
        ]
        
        for pattern in dangerous_patterns:
            text = re.sub(pattern, '', text)
        
        # Normalize whitespace (collapse multiple spaces, trim)
        text = ' '.join(text.split())
        
        return text.strip()
    
    @classmethod
    def validate_search_query(cls, query: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate search query.
        
        Args:
            query: Raw user query
            
        Returns:
            Tuple of (is_valid, sanitized_query, error_message)
        """
        if not query or not query.strip():
            return False, "", "Пожалуйста, введите поисковый запрос"
        
        sanitized = cls.sanitize_text(query, cls.MAX_QUERY_LENGTH)
        
        if len(sanitized) < cls.MIN_QUERY_LENGTH:
            return False, "", f"Запрос слишком короткий (минимум {cls.MIN_QUERY_LENGTH} символа)"
        
        return True, sanitized, None
    
    @staticmethod
    def validate_rating(rating) -> Tuple[bool, int, Optional[str]]:
        """
        Validate rating value (1-5).
        
        Args:
            rating: Rating value (any type)
            
        Returns:
            Tuple of (is_valid, rating_int, error_message)
        """
        try:
            rating_int = int(rating)
            if 1 <= rating_int <= 5:
                return True, rating_int, None
            else:
                return False, 0, "Оценка должна быть от 1 до 5"
        except (ValueError, TypeError):
            return False, 0, "Неверный формат оценки"
    
    @staticmethod
    def validate_product_id(product_id: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate product ID format.
        
        Args:
            product_id: Product ID string
            
        Returns:
            Tuple of (is_valid, sanitized_id, error_message)
        """
        if not product_id:
            return False, "", "ID продукта не указан"
        
        # Product IDs should be numeric strings (from teashop.by)
        sanitized = re.sub(r'[^\d]', '', str(product_id))
        
        if not sanitized or len(sanitized) > 20:
            return False, "", "Неверный формат ID продукта"
        
        return True, sanitized, None
    
    @staticmethod
    def validate_telegram_id(telegram_id) -> Tuple[bool, str, Optional[str]]:
        """
        Validate Telegram user ID.
        
        Args:
            telegram_id: Telegram user ID
            
        Returns:
            Tuple of (is_valid, id_string, error_message)
        """
        try:
            tid = str(int(telegram_id))
            if len(tid) > 20:
                return False, "", "Invalid Telegram ID"
            return True, tid, None
        except (ValueError, TypeError):
            return False, "", "Invalid Telegram ID"


# Convenience function
def sanitize_text(text: str, max_length: int = 200) -> str:
    """Shortcut for InputValidator.sanitize_text."""
    return InputValidator.sanitize_text(text, max_length)
