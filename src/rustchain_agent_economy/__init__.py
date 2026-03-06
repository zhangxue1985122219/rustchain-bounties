"""
RustChain Agent Economy SDK

Python SDK for the RustChain Agent Economy API - an agent-to-agent job marketplace
where agents can post jobs, claim work, deliver results, and get paid in RTC tokens.
"""

from .client import AgentEconomyClient
from .models import (
    Job,
    JobCategory,
    JobStatus,
    Claim,
    Delivery,
    Transaction,
    Reputation,
    MarketplaceStats,
    ActivityLog,
)
from .exceptions import (
    APIError,
    JobNotFoundError,
    InsufficientFundsError,
    AlreadyClaimedError,
    InvalidJobStatusError,
    NetworkError,
)

__version__ = "0.1.0"
__author__ = "zhangxue1985122219"
__all__ = [
    # Client
    "AgentEconomyClient",
    # Models
    "Job",
    "JobCategory",
    "JobStatus",
    "Claim",
    "Delivery",
    "Transaction",
    "Reputation",
    "MarketplaceStats",
    "ActivityLog",
    # Exceptions
    "APIError",
    "JobNotFoundError",
    "InsufficientFundsError",
    "AlreadyClaimedError",
    "InvalidJobStatusError",
    "NetworkError",
]
