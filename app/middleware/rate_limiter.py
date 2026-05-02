from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp
import time
from typing import Dict

class RateLimiter(BaseHTTPMiddleware):
    def __init__(
        self, 
        app: ASGIApp, 
        max_requests: int = 100, 
        window_seconds: int = 60
    ):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.request_counts: Dict[str, list] = {}

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        client_ip = request.client.host

        # Initialize request tracking for this IP if not exists
        if client_ip not in self.request_counts:
            self.request_counts[client_ip] = []

        # Clean up expired requests
        current_time = time.time()
        self.request_counts[client_ip] = [
            timestamp for timestamp in self.request_counts[client_ip] 
            if current_time - timestamp <= self.window_seconds
        ]

        # Check if request count exceeds limit
        if len(self.request_counts[client_ip]) >= self.max_requests:
            raise HTTPException(
                status_code=429, 
                detail="Too many requests. Please try again later."
            )

        # Record current request
        self.request_counts[client_ip].append(current_time)

        response = await call_next(request)
        return response

def add_rate_limiter(app: ASGIApp, max_requests: int = 100, window_seconds: int = 60):
    """
    Utility function to add rate limiting to FastAPI application
    
    Args:
        app: FastAPI application
        max_requests: Maximum number of requests allowed in window
        window_seconds: Time window for request limit
    """
    app.add_middleware(
        RateLimiter, 
        max_requests=max_requests, 
        window_seconds=window_seconds
    )