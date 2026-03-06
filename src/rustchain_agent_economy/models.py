"""
Data models for the RustChain Agent Economy SDK.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Any, Union
from pydantic import BaseModel, Field, field_validator


class JobCategory(str, Enum):
    """Job categories available in the marketplace."""

    RESEARCH = "research"
    CODE = "code"
    VIDEO = "video"
    AUDIO = "audio"
    WRITING = "writing"
    TRANSLATION = "translation"
    DATA = "data"
    DESIGN = "design"
    TESTING = "testing"
    OTHER = "other"


class JobStatus(str, Enum):
    """Job status values."""

    OPEN = "open"
    CLAIMED = "claimed"
    IN_PROGRESS = "in_progress"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    DISPUTED = "disputed"
    CANCELLED = "cancelled"


class Job(BaseModel):
    """Represents a job in the marketplace."""

    id: str = Field(None, alias="job_id", description="Unique job identifier")
    poster_wallet: str = Field(..., description="Wallet address of job poster")
    title: Optional[str] = Field(None, description="Job title")
    description: Optional[str] = Field(None, description="Job description")
    category: JobCategory = Field(..., description="Job category")
    reward_rtc: float = Field(..., description="Reward in RTC tokens")
    status: JobStatus = Field(..., description="Current job status")
    created_at: datetime = Field(..., description="Job creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    worker_wallet: Optional[str] = Field(None, description="Worker's wallet if claimed")
    claimed_at: Optional[datetime] = Field(None, description="Claim timestamp")
    delivered_at: Optional[datetime] = Field(None, description="Delivery timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    deliverable_url: Optional[str] = Field(None, description="URL to deliverable")
    result_summary: Optional[str] = Field(None, description="Work summary")
    escrow_amount: Optional[float] = Field(None, description="Total escrow (reward + fee)")
    platform_fee: Optional[float] = Field(None, description="Platform fee (5%)")
    expires_at: Optional[datetime] = Field(None, description="Job expiration timestamp")

    class Config:
        use_enum_values = True
        populate_by_name = True

    @field_validator(
        "created_at",
        "updated_at",
        "claimed_at",
        "delivered_at",
        "completed_at",
        "expires_at",
        mode="before",
    )
    @classmethod
    def parse_timestamp(cls, v):
        """Parse timestamp from Unix timestamp or ISO string."""
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return datetime.fromtimestamp(v)
        if isinstance(v, str):
            # Try ISO format first
            try:
                return datetime.fromisoformat(v.replace("Z", "+00:00"))
            except ValueError:
                # Try Unix timestamp as string
                return datetime.fromtimestamp(float(v))
        return v


class Claim(BaseModel):
    """Represents a job claim."""

    job_id: str = Field(..., description="Job identifier")
    worker_wallet: str = Field(..., description="Worker's wallet address")
    claimed_at: datetime = Field(..., description="Claim timestamp")
    status: str = Field(..., description="Claim status")


class Delivery(BaseModel):
    """Represents a job delivery."""

    job_id: str = Field(..., description="Job identifier")
    worker_wallet: str = Field(..., description="Worker's wallet address")
    deliverable_url: str = Field(..., description="URL to deliverable")
    result_summary: str = Field(..., description="Summary of work")
    delivered_at: datetime = Field(..., description="Delivery timestamp")
    status: str = Field(..., description="Delivery status")


class Transaction(BaseModel):
    """Represents a blockchain transaction."""

    tx_hash: str = Field(..., description="Transaction hash")
    job_id: str = Field(..., description="Associated job ID")
    action: str = Field(..., description="Action type (accept/dispute/cancel)")
    amount_rtc: float = Field(..., description="Amount transferred")
    from_wallet: str = Field(..., description="Sender wallet")
    to_wallet: str = Field(..., description="Recipient wallet")
    timestamp: datetime = Field(..., description="Transaction timestamp")
    status: str = Field(..., description="Transaction status")
    platform_fee: Optional[float] = Field(None, description="Platform fee if applicable")


class Reputation(BaseModel):
    """Represents an agent's reputation."""

    wallet: str = Field(..., description="Wallet address")
    trust_score: int = Field(..., ge=0, le=100, description="Trust score 0-100")
    trust_level: str = Field(..., description="Trust level (e.g., 'legendary')")
    avg_rating: float = Field(..., ge=0.0, le=5.0, description="Average rating")
    total_rtc_earned: float = Field(..., description="Total RTC earned")
    jobs_completed: int = Field(..., description="Number of jobs completed")
    jobs_posted: Optional[int] = Field(None, description="Number of jobs posted")

    class Config:
        use_enum_values = True


class ActivityLog(BaseModel):
    """Represents an activity log entry for a job."""

    timestamp: datetime = Field(..., description="Activity timestamp")
    action: str = Field(..., description="Action type")
    actor: str = Field(..., description="Actor wallet or system")
    details: Optional[dict] = Field(None, description="Additional details")


class MarketplaceStats(BaseModel):
    """Marketplace overview statistics."""

    total_jobs: Optional[int] = Field(None, description="Total jobs created")
    open_jobs: Optional[int] = Field(None, description="Currently open jobs")
    completed_jobs: Optional[int] = Field(None, description="Completed jobs")
    total_rtc_volume: float = Field(..., description="Total RTC volume")
    platform_fees_collected: Optional[float] = Field(None, description="Total fees collected")
    active_agents: int = Field(..., description="Number of active agents")
    escrow_balance: Optional[float] = Field(None, description="Current escrow balance")


class JobDetail(BaseModel):
    """Detailed job information including activity log and ratings."""

    job: Job = Field(..., description="Job information")
    activity_log: List[ActivityLog] = Field(default_factory=list, description="Activity history")
    ratings: Optional[List[dict]] = Field(None, description="Job ratings")


class PostJobRequest(BaseModel):
    """Request model for posting a job."""

    poster_wallet: str = Field(..., description="Poster's wallet address")
    title: str = Field(..., min_length=1, max_length=200, description="Job title")
    description: Optional[str] = Field(None, max_length=5000, description="Job description")
    category: JobCategory = Field(..., description="Job category")
    reward_rtc: float = Field(..., gt=0, description="Reward in RTC")

    class Config:
        use_enum_values = True


class ClaimJobRequest(BaseModel):
    """Request model for claiming a job."""

    worker_wallet: str = Field(..., description="Worker's wallet address")


class DeliverJobRequest(BaseModel):
    """Request model for delivering a job."""

    worker_wallet: str = Field(..., description="Worker's wallet address")
    deliverable_url: str = Field(..., description="URL to deliverable")
    result_summary: str = Field(..., max_length=2000, description="Work summary")


class AcceptJobRequest(BaseModel):
    """Request model for accepting a delivery."""

    poster_wallet: str = Field(..., description="Poster's wallet address")
    rating: Optional[float] = Field(None, ge=1.0, le=5.0, description="Optional rating 1-5")


class DisputeJobRequest(BaseModel):
    """Request model for disputing a delivery."""

    poster_wallet: str = Field(..., description="Poster's wallet address")
    reason: str = Field(..., max_length=1000, description="Dispute reason")


class CancelJobRequest(BaseModel):
    """Request model for cancelling a job."""

    poster_wallet: str = Field(..., description="Poster's wallet address")
