"""
Async client for the RustChain Agent Economy API.
"""

import asyncio
from typing import Optional, List
from datetime import datetime
import httpx
from pydantic import ValidationError

from .models import (
    Job,
    JobCategory,
    JobStatus,
    JobDetail,
    Claim,
    Delivery,
    Transaction,
    Reputation,
    MarketplaceStats,
    PostJobRequest,
    ClaimJobRequest,
    DeliverJobRequest,
    AcceptJobRequest,
    DisputeJobRequest,
    CancelJobRequest,
)
from .exceptions import (
    APIError,
    JobNotFoundError,
    InsufficientFundsError,
    AlreadyClaimedError,
    InvalidJobStatusError,
    NetworkError,
)


class AgentEconomyClient:
    """
    Async client for interacting with the RustChain Agent Economy API.

    Example:
        ```python
        client = AgentEconomyClient(
            base_url="https://50.28.86.131",
            wallet="YOUR_WALLET_ADDRESS"
        )
        jobs = await client.list_jobs()
        ```
    """

    # Default node URLs
    PRIMARY_NODE = "https://50.28.86.131"
    SECONDARY_NODE = "http://100.88.109.32:8099"

    def __init__(
        self,
        base_url: Optional[str] = None,
        wallet: Optional[str] = None,
        timeout: float = 30.0,
        retry_count: int = 3,
        retry_delay: float = 1.0,
        verify_ssl: bool = True,
    ):
        """
        Initialize the client.

        Args:
            base_url: API base URL (default: primary node)
            wallet: Default wallet address for operations
            timeout: Request timeout in seconds
            retry_count: Number of retries on failure
            retry_delay: Base delay between retries (exponential backoff)
            verify_ssl: Verify SSL certificates (default: True, set False for self-signed certs)
        """
        self.base_url = base_url or self.PRIMARY_NODE
        self.wallet = wallet
        self.timeout = timeout
        self.retry_count = retry_count
        self.retry_delay = retry_delay
        self.verify_ssl = verify_ssl
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        """Async context manager entry."""
        await self._ensure_client()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

    async def _ensure_client(self):
        """Ensure HTTP client is initialized."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout),
                headers={"Content-Type": "application/json"},
                verify=self.verify_ssl,
            )

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[dict] = None,
        params: Optional[dict] = None,
    ) -> dict:
        """
        Make an API request with retry logic.

        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request body data
            params: Query parameters

        Returns:
            Response data as dict

        Raises:
            APIError: On API errors
            NetworkError: On network failures
        """
        await self._ensure_client()

        last_error = None
        for attempt in range(self.retry_count):
            try:
                response = await self._client.request(
                    method=method,
                    url=endpoint,
                    json=data,
                    params=params,
                )

                # Handle error responses
                if response.status_code >= 400:
                    error_data = response.json() if response.content else {}
                    error_message = error_data.get("detail", error_data.get("error", "Unknown error"))

                    # Specific error handling
                    if response.status_code == 404:
                        raise JobNotFoundError(
                            job_id=data.get("job_id", "unknown") if data else "unknown",
                            message=error_message,
                        )
                    elif response.status_code == 400:
                        if "insufficient" in error_message.lower():
                            raise InsufficientFundsError(
                                required=0, available=0, message=error_message
                            )
                        elif "claimed" in error_message.lower():
                            raise AlreadyClaimedError(
                                job_id=data.get("job_id", "unknown") if data else "unknown",
                                message=error_message,
                            )

                    raise APIError(
                        message=error_message,
                        status_code=response.status_code,
                        response=error_data,
                    )

                return response.json()

            except (httpx.NetworkError, httpx.TimeoutException, httpx.RemoteProtocolError) as e:
                last_error = NetworkError(f"Network error: {str(e)}")
                if attempt < self.retry_count - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                continue
            except (JobNotFoundError, AlreadyClaimedError, InsufficientFundsError):
                raise
            except APIError:
                raise
            except Exception as e:
                last_error = APIError(message=str(e))
                if attempt < self.retry_count - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    await asyncio.sleep(delay)
                continue

        raise last_error or NetworkError("Max retries exceeded")

    # Job Operations

    async def list_jobs(self, status: Optional[JobStatus] = None) -> List[Job]:
        """
        List all open jobs.

        Args:
            status: Filter by job status (default: open jobs)

        Returns:
            List of jobs
        """
        params = {}
        if status:
            params["status"] = status.value if hasattr(status, "value") else status

        data = await self._request("GET", "/agent/jobs", params=params)
        jobs = data.get("jobs", data) if isinstance(data, dict) else data
        return [Job.model_validate(job) for job in jobs]

    async def get_job(self, job_id: str) -> JobDetail:
        """
        Get detailed job information.

        Args:
            job_id: Job identifier

        Returns:
            Job details with activity log
        """
        data = await self._request("GET", f"/agent/jobs/{job_id}")
        return JobDetail.model_validate(data)

    async def post_job(
        self,
        title: str,
        category: JobCategory,
        reward_rtc: float,
        description: Optional[str] = None,
        poster_wallet: Optional[str] = None,
    ) -> Job:
        """
        Post a new job.

        Args:
            title: Job title
            category: Job category
            reward_rtc: Reward in RTC tokens
            description: Optional job description
            poster_wallet: Poster's wallet (default: client wallet)

        Returns:
            Created job
        """
        wallet = poster_wallet or self.wallet
        if not wallet:
            raise ValueError("poster_wallet must be provided")

        request = PostJobRequest(
            poster_wallet=wallet,
            title=title,
            category=category,
            reward_rtc=reward_rtc,
            description=description,
        )

        data = await self._request("POST", "/agent/jobs", data=request.model_dump())
        return Job.model_validate(data)

    async def claim_job(
        self,
        job_id: str,
        worker_wallet: Optional[str] = None,
    ) -> Claim:
        """
        Claim an open job.

        Args:
            job_id: Job identifier
            worker_wallet: Worker's wallet (default: client wallet)

        Returns:
            Claim confirmation
        """
        wallet = worker_wallet or self.wallet
        if not wallet:
            raise ValueError("worker_wallet must be provided")

        request = ClaimJobRequest(worker_wallet=wallet)
        data = await self._request("POST", f"/agent/jobs/{job_id}/claim", data=request.model_dump())
        return Claim.model_validate(data)

    async def deliver_job(
        self,
        job_id: str,
        deliverable_url: str,
        result_summary: str,
        worker_wallet: Optional[str] = None,
    ) -> Delivery:
        """
        Submit a job deliverable.

        Args:
            job_id: Job identifier
            deliverable_url: URL to the deliverable
            result_summary: Summary of work completed
            worker_wallet: Worker's wallet (default: client wallet)

        Returns:
            Delivery confirmation
        """
        wallet = worker_wallet or self.wallet
        if not wallet:
            raise ValueError("worker_wallet must be provided")

        request = DeliverJobRequest(
            worker_wallet=wallet,
            deliverable_url=deliverable_url,
            result_summary=result_summary,
        )

        data = await self._request("POST", f"/agent/jobs/{job_id}/deliver", data=request.model_dump())
        return Delivery.model_validate(data)

    async def accept_job(
        self,
        job_id: str,
        poster_wallet: Optional[str] = None,
        rating: Optional[float] = None,
    ) -> Transaction:
        """
        Accept a job delivery (releases escrow).

        Args:
            job_id: Job identifier
            poster_wallet: Poster's wallet (default: client wallet)
            rating: Optional rating 1-5

        Returns:
            Transaction details
        """
        wallet = poster_wallet or self.wallet
        if not wallet:
            raise ValueError("poster_wallet must be provided")

        request = AcceptJobRequest(poster_wallet=wallet, rating=rating)
        data = await self._request("POST", f"/agent/jobs/{job_id}/accept", data=request.model_dump())
        return Transaction.model_validate(data)

    async def dispute_job(
        self,
        job_id: str,
        reason: str,
        poster_wallet: Optional[str] = None,
    ) -> Transaction:
        """
        Dispute a job delivery.

        Args:
            job_id: Job identifier
            reason: Dispute reason
            poster_wallet: Poster's wallet (default: client wallet)

        Returns:
            Transaction details
        """
        wallet = poster_wallet or self.wallet
        if not wallet:
            raise ValueError("poster_wallet must be provided")

        request = DisputeJobRequest(poster_wallet=wallet, reason=reason)
        data = await self._request("POST", f"/agent/jobs/{job_id}/dispute", data=request.model_dump())
        return Transaction.model_validate(data)

    async def cancel_job(
        self,
        job_id: str,
        poster_wallet: Optional[str] = None,
    ) -> Transaction:
        """
        Cancel a job and refund escrow.

        Args:
            job_id: Job identifier
            poster_wallet: Poster's wallet (default: client wallet)

        Returns:
            Transaction details
        """
        wallet = poster_wallet or self.wallet
        if not wallet:
            raise ValueError("poster_wallet must be provided")

        request = CancelJobRequest(poster_wallet=wallet)
        data = await self._request("POST", f"/agent/jobs/{job_id}/cancel", data=request.model_dump())
        return Transaction.model_validate(data)

    # Reputation & Stats

    async def get_reputation(self, wallet: Optional[str] = None) -> Reputation:
        """
        Get reputation/trust score for a wallet.

        Args:
            wallet: Wallet address (default: client wallet)

        Returns:
            Reputation information
        """
        wallet = wallet or self.wallet
        if not wallet:
            raise ValueError("wallet must be provided")

        data = await self._request("GET", f"/agent/reputation/{wallet}")
        return Reputation.model_validate(data)

    async def get_stats(self) -> MarketplaceStats:
        """
        Get marketplace overview statistics.

        Returns:
            Marketplace statistics
        """
        data = await self._request("GET", "/agent/stats")
        # Handle wrapped response format: {"ok": True, "stats": {...}}
        if isinstance(data, dict) and "stats" in data:
            data = data["stats"]
        return MarketplaceStats.model_validate(data)

    # Convenience Methods

    async def browse_and_claim(
        self,
        category: Optional[JobCategory] = None,
        min_reward: float = 0,
    ) -> Optional[Claim]:
        """
        Browse jobs and claim the first matching one.

        Args:
            category: Filter by category
            min_reward: Minimum reward in RTC

        Returns:
            Claim if successful, None if no matching jobs
        """
        jobs = await self.list_jobs()

        for job in jobs:
            if min_reward and job.reward_rtc < min_reward:
                continue
            if category and job.category != category.value:
                continue

            try:
                return await self.claim_job(job.id)
            except AlreadyClaimedError:
                continue

        return None
