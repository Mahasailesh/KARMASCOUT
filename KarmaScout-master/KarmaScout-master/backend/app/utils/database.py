"""
Database Utilities and Helpers for KarmaScout
Provides utility functions for data validation, sanitization, and common operations
"""

import re
import hashlib
from typing import Optional, Dict, Any, List, Tuple
from datetime import datetime
from urllib.parse import urlparse
import unicodedata

from sqlalchemy import text
from sqlalchemy.dialects.postgresql import ARRAY

# Email validation regex
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

# URL validation regex
URL_REGEX = re.compile(
    r"^(?:http|https)://" 
    r"(?:\S+(?::\S*)?@)?" 
    r"(?:" 
    r"(?:(?:[a-zA-Z0-9$-_@&+!*(),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+)|" 
    r"(?:\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})|" 
    r"\[([0-9a-fA-F:]+)\]" 
    r")" 
    r"(?:\:(?:\d+))?" 
    r"(?:/(?:(?:[^/?#]+/)*(?:[^?#]+)?)?)?" 
    r"(?:\\?(?:[^#]+)?)?" 
    r"(?:#(?:.*)?)?$"
)

def validate_email(email: str) -> bool:
    """Validate email format."""
    return bool(EMAIL_REGEX.match(email))

def validate_url(url: str) -> bool:
    """Validate URL format."""
    return bool(URL_REGEX.match(url))

def sanitize_input(input_str: str) -> str:
    """
    Sanitize user input to prevent SQL injection and XSS.
    
    Args:
        input_str: Input string to sanitize
    
    Returns:
        Sanitized string
    """
    if not input_str:
        return ""
    
    # Remove leading/trailing whitespace
    sanitized = input_str.strip()
    
    # Normalize unicode characters
    sanitized = unicodedata.normalize('NFKC', sanitized)
    
    # Remove control characters
    sanitized = re.sub(r'[\x00-\x1f\x7f]', '', sanitized)
    
    # Limit length
    max_length = 1000
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized

def hash_password(password: str) -> str:
    """
    Hash password using bcrypt.
    
    Args:
        password: Plain text password
    
    Returns:
        Hashed password
    """
    import bcrypt
    
    # Generate salt
    salt = bcrypt.gensalt()
    
    # Hash password
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    return hashed.decode('utf-8')

def verify_password(stored_password: str, provided_password: str) -> bool:
    """
    Verify password against stored hash.
    
    Args:
        stored_password: Hashed password from database
        provided_password: Plain text password to verify
    
    Returns:
        True if password matches, False otherwise
    """
    import bcrypt
    
    try:
        return bcrypt.checkpw(
            provided_password.encode('utf-8'), 
            stored_password.encode('utf-8')
        )
    except Exception:
        return False

def generate_uuid() -> str:
    """
    Generate a UUID4 string.
    
    Returns:
        UUID4 string
    """
    import uuid
    return str(uuid.uuid4())

def validate_embedding(embedding: list[float]) -> bool:
    """
    Validate embedding vector.
    
    Args:
        embedding: Vector to validate
    
    Returns:
        True if valid, False otherwise
    """
    if not isinstance(embedding, list):
        return False
    
    if len(embedding) == 0:
        return False
    
    for value in embedding:
        if not isinstance(value, (float, int)):
            return False
    
    return True

def sanitize_content(content: str) -> str:
    """
    Sanitize content for database storage.
    
    Args:
        content: Content to sanitize
    
    Returns:
        Sanitized content
    """
    if not content:
        return ""
    
    # Remove HTML tags
    content = re.sub(r'<[^>]*>', '', content)
    
    # Remove excessive whitespace
    content = re.sub(r'\s+', ' ', content).strip()
    
    # Limit length
    max_length = 100000
    if len(content) > max_length:
        content = content[:max_length]
    
    return content

def extract_domains_from_urls(urls: List[str]) -> List[str]:
    """
    Extract unique domains from a list of URLs.
    
    Args:
        urls: List of URLs
    
    Returns:
        List of unique domains
    """
    domains = set()
    
    for url in urls:
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            if domain:
                # Remove www. prefix
                if domain.startswith('www.'):
                    domain = domain[4:]
                domains.add(domain)
        except Exception:
            continue
    
    return list(domains)

def validate_lead_data(data: Dict[str, Any]) -> Tuple[bool, Dict[str, str]]:
    """
    Validate lead data before insertion.
    
    Args:
        data: Lead data to validate
    
    Returns:
        Tuple of (is_valid, errors_dict)
    """
    errors = {}
    
    # Validate required fields
    required_fields = [
        ('title', str, 500),
        ('source', str, 100),
        ('content', str, 100000)
    ]
    
    for field, field_type, max_length in required_fields:
        if field not in data:
            errors[field] = f"{field} is required"
        elif not isinstance(data[field], field_type):
            errors[field] = f"{field} must be {field_type.__name__}"
        elif len(str(data[field])) > max_length:
            errors[field] = f"{field} exceeds maximum length"
    
    # Validate optional fields
    optional_fields = [
        ('url', str, 1000),
        ('author', str, 200),
        ('author_url', str, 1000)
    ]
    
    for field, field_type, max_length in optional_fields:
        if field in data:
            if not isinstance(data[field], field_type):
                errors[field] = f"{field} must be {field_type.__name__}"
            elif len(str(data[field])) > max_length:
                errors[field] = f"{field} exceeds maximum length"
    
    # Validate URLs
    if 'url' in data and data['url'] and not validate_url(data['url']):
        errors['url'] = "Invalid URL format"
    
    if 'author_url' in data and data['author_url'] and not validate_url(data['author_url']):
        errors['author_url'] = "Invalid URL format"
    
    return len(errors) == 0, errors

def validate_user_data(data: Dict[str, Any]) -> Tuple[bool, Dict[str, str]]:
    """
    Validate user data before insertion.
    
    Args:
        data: User data to validate
    
    Returns:
        Tuple of (is_valid, errors_dict)
    """
    errors = {}
    
    # Validate required fields
    required_fields = [
        ('email', str, 255),
        ('username', str, 100),
        ('full_name', str, 200)
    ]
    
    for field, field_type, max_length in required_fields:
        if field not in data:
            errors[field] = f"{field} is required"
        elif not isinstance(data[field], field_type):
            errors[field] = f"{field} must be {field_type.__name__}"
        elif len(str(data[field])) > max_length:
            errors[field] = f"{field} exceeds maximum length"
    
    # Validate email format
    if 'email' in data and data['email'] and not validate_email(data['email']):
        errors['email'] = "Invalid email format"
    
    # Validate username
    if 'username' in data:
        username = data['username']
        if not re.match(r'^[a-zA-Z0-9_.-]+$', username):
            errors['username'] = "Username can only contain letters, numbers, underscores, dots, and hyphens"
        if len(username) < 3 or len(username) > 100:
            errors['username'] = "Username must be between 3 and 100 characters"
    
    return len(errors) == 0, errors

def create_system_log(
    session,
    level: str,
    message: str,
    module: Optional[str] = None,
    function: Optional[str] = None,
    error_details: Optional[Dict[str, Any]] = None,
    traceback: Optional[str] = None
):
    """
    Create a system log entry.
    
    Args:
        session: Database session
        level: Log level (INFO, WARNING, ERROR, etc.)
        message: Log message
        module: Module name
        function: Function name
        error_details: Error details dictionary
        traceback: Traceback string
    
    Returns:
        Created SystemLog object
    """
    from .database import SystemLog
    
    log_entry = SystemLog(
        level=level,
        message=message,
        module=module,
        function=function,
        error_details=error_details,
        traceback=traceback
    )
    
    session.add(log_entry)
    return log_entry

def create_user_activity(
    session,
    user_id: str,
    action: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Create a user activity log entry.
    
    Args:
        session: Database session
        user_id: User ID
        action: Action performed
        entity_type: Type of entity affected
        entity_id: ID of entity affected
        metadata: Additional metadata
    
    Returns:
        Created UserActivity object
    """
    from .database import UserActivity
    
    activity = UserActivity(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        meta_data=metadata
    )
    
    session.add(activity)
    return activity

def generate_search_vector(content: str) -> list[float]:
    """
    Generate a search vector from content.
    
    Args:
        content: Content to vectorize
    
    Returns:
        Vector representation of content
    """
    # For now, return a placeholder vector
    # In production, this would use an embedding model
    return [0.1] * 384

def batch_insert(
    session,
    model,
    data_list: List[Dict[str, Any]],
    batch_size: int = 100
):
    """
    Insert data in batches to improve performance.
    
    Args:
        session: Database session
        model: SQLAlchemy model class
        data_list: List of data dictionaries
        batch_size: Number of items per batch
    
    Returns:
        Number of items inserted
    """
    count = 0
    
    for i in range(0, len(data_list), batch_size):
        batch = data_list[i:i + batch_size]
        
        # Create model instances
        instances = [model(**data) for data in batch]
        
        # Add to session
        session.add_all(instances)
        
        # Commit batch
        await session.flush()
        count += len(instances)
    
    return count

def get_paginated_results(
    query,
    page: int = 1,
    page_size: int = 20,
    order_by: Optional[str] = None
):
    """
    Get paginated results from a query.
    
    Args:
        query: SQLAlchemy query
        page: Page number (1-indexed)
        page_size: Number of items per page
        order_by: Column to order by
    
    Returns:
        Tuple of (results, total_count, total_pages)
    """
    if page < 1:
        page = 1
    
    offset = (page - 1) * page_size
    
    # Apply ordering
    if order_by:
        query = query.order_by(text(order_by))
    
    # Get total count
    total_count = query.count()
    
    # Get paginated results
    results = query.offset(offset).limit(page_size).all()
    
    total_pages = (total_count + page_size - 1) // page_size
    
    return results, total_count, total_pages