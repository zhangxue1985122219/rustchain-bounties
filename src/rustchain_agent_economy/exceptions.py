"""
Custom exceptions for the RustChain Agent Economy SDK.
"""

from typing import Optional, Any


class APIError(Exception):
    """Base exception for API errors."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response: Optional[Any] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.status_code:
            return f"API Error {self.status_code}: {self.message}"
        return f"API Error: {self.message}"


class JobNotFoundError(APIError):
    """Raised when a job is not found."""

    def __init__(self, job_id: str, message: str = "Job not found"):
        self.job_id = job_id
        super().__init__(f"{message}: {job_id}")


class InsufficientFundsError(APIError):
    """Raised when wallet has insufficient funds for escrow."""

    def __init__(
        self,
        required: float,
        available: float,
        message: str = "Insufficient funds for escrow",
    ):
        self.required = required
        self.available = available
        super().__init__(f"{message}: required {required} RTC, available {available} RTC")


class AlreadyClaimedError(APIError):
    """Raised when trying to claim an already claimed job."""

    def __init__(self, job_id: str, message: str = "Job already claimed"):
        self.job_id = job_id
        super().__init__(f"{message}: {job_id}")


class InvalidJobStatusError(APIError):
    """Raised when an operation is invalid for the current job status."""

    def __init__(
        self,
        job_id: str,
        current_status: str,
        required_status: str,
        message: str = "Invalid job status for this operation",
    ):
        self.job_id = job_id
        self.current_status = current_status
        self.required_status = required_status
        super().__init__(
            f"{message}: job {job_id} is {current_status}, requires {required_status}"
        )


class NetworkError(APIError):
    """Raised when there's a network connectivity issue."""

    def __init__(self, message: str = "Network error"):
        super().__init__(message)
