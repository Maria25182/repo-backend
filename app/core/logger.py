from typing import Dict, Any
import logging
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime

class SecurityLogger:
    """
    Specialized logger for security-related events with configurable logging handlers.
    """
    
    def __init__(self, log_dir: str = 'logs/security'):
        """
        Initialize security event logger with file and console handlers.
        
        Args:
            log_dir (str): Directory for storing security log files
        """
        # Ensure log directory exists
        os.makedirs(log_dir, exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger('security_logger')
        self.logger.setLevel(logging.INFO)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            # Rotating File Handler
            file_handler = RotatingFileHandler(
                filename=os.path.join(log_dir, f'security_{datetime.now().strftime("%Y%m%d")}.log'),
                maxBytes=10*1024*1024,  # 10 MB
                backupCount=5
            )
            file_handler.setFormatter(logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            ))
            
            # Console Handler
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(logging.Formatter(
                '%(levelname)s: %(message)s'
            ))
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def log_login_attempt(self, username: str, success: bool, ip_address: str = None) -> None:
        """
        Log login attempt details.
        
        Args:
            username (str): Username of login attempt
            success (bool): Whether login was successful
            ip_address (str, optional): IP address of login attempt
        """
        log_data = {
            'username': username,
            'success': success,
            'ip_address': ip_address or 'Unknown'
        }
        
        log_method = self.logger.info if success else self.logger.warning
        log_method(f"Login {'Successful' if success else 'Failed'}: {log_data}")
    
    def log_password_complexity_failure(self, username: str, failure_reason: str) -> None:
        """
        Log password complexity validation failures.
        
        Args:
            username (str): Username associated with password failure
            failure_reason (str): Specific reason for password complexity failure
        """
        self.logger.warning(f"Password Complexity Failure - User: {username}, Reason: {failure_reason}")
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]) -> None:
        """
        Generic method for logging various security events.
        
        Args:
            event_type (str): Type of security event
            details (Dict[str, Any]): Event details
        """
        self.logger.info(f"Security Event [{event_type}]: {details}")

# Singleton instance for easy global access
security_logger = SecurityLogger()