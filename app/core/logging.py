import logging
from logging.handlers import RotatingFileHandler
import os
from typing import Optional

def configure_logger(
    name: str, 
    log_file: Optional[str] = None, 
    log_level: int = logging.INFO,
    max_bytes: int = 10 * 1024 * 1024,  # 10 MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Create and configure a logger with security-focused configurations.
    
    Args:
        name (str): Name of the logger
        log_file (Optional[str]): Path to log file. If None, logs to console
        log_level (int): Logging level (default: logging.INFO)
        max_bytes (int): Maximum log file size before rotation
        backup_count (int): Number of backup log files to keep
    
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    # Create formatter with security-relevant details
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(name)s | %(message)s | '
        'PID:%(process)d | %(pathname)s:%(lineno)d',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (if log_file provided)
    if log_file:
        # Ensure log directory exists
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        file_handler = RotatingFileHandler(
            log_file, 
            maxBytes=max_bytes, 
            backupCount=backup_count
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger

def log_security_event(
    logger: logging.Logger, 
    event_type: str, 
    user_id: Optional[str] = None, 
    details: Optional[dict] = None
):
    """
    Log security-related events with structured information.
    
    Args:
        logger (logging.Logger): Logger instance
        event_type (str): Type of security event
        user_id (Optional[str]): ID of user involved in event
        details (Optional[dict]): Additional event details
    """
    log_data = {
        'event_type': event_type,
        'user_id': user_id or 'UNKNOWN',
        'details': details or {}
    }
    
    logger.info(f"SECURITY_EVENT: {log_data}")

# Security logging setup
security_logger = configure_logger(
    name='security', 
    log_file='logs/security.log',
    log_level=logging.INFO
)

# Application logging setup
app_logger = configure_logger(
    name='application', 
    log_file='logs/app.log',
    log_level=logging.INFO
)

# Error logging setup
error_logger = configure_logger(
    name='error', 
    log_file='logs/error.log',
    log_level=logging.ERROR
)