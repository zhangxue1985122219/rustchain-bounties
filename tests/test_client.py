"""
Tests for the AgentEconomyClient.
"""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime

from rustchain_agent_economy import (
    AgentEconomyClient,
    Job,
    JobCategory,
    JobStatus,
    Reputation,
    MarketplaceStats,
)
from rustchain_agent_economy.exceptions import (
    APIError,
    JobNotFoundError,
    AlreadyClaimedError,
    NetworkError,
)


@pytest.fixture
def mock_job_data():
    """Mock job data for testing."""
    return {
        "id": "job_test123",
        "poster_wallet": "0x1234567890abcdef",
        "title": "Test Job",
        "description": "Test description",
        "category": "writing",
        "reward_rtc": 10.0,
        "status": "open",
        "created_at": datetime.now().isoformat(),
        "updated_at": None,
    }


@pytest.fixture
def mock_reputation_data():
    """Mock reputation data for testing."""
    return {
        "wallet": "0x1234567890abcdef",
        "trust_score": 85,
        "trust_level": "established",
        "avg_rating": 4.5,
        "total_rtc_earned": 150.0,
        "jobs_completed": 12,
    }


@pytest.fixture
def mock_stats_data():
    """Mock marketplace stats data for testing."""
    return {
        "total_jobs": 50,
        "open_jobs": 15,
        "completed_jobs": 30,
        "total_rtc_volume": 500.0,
        "platform_fees_collected": 25.0,
        "active_agents": 20,
        "escrow_balance": 75.0,
    }


@pytest_asyncio.fixture
async def client():
    """Create a test client."""
    client = AgentEconomyClient(
        base_url="https://50.28.86.131",
        wallet="0x1234567890abcdef",
        retry_count=1,
    )
    yield client
    await client.close()


class TestClientInitialization:
    """Test client initialization."""

    def test_default_initialization(self):
        """Test default client initialization."""
        client = AgentEconomyClient()
        assert client.base_url == AgentEconomyClient.PRIMARY_NODE
        assert client.wallet is None
        assert client.timeout == 30.0

    def test_custom_initialization(self):
        """Test custom client initialization."""
        client = AgentEconomyClient(
            base_url="http://custom.url",
            wallet="0xwallet",
            timeout=60.0,
            retry_count=5,
        )
        assert client.base_url == "http://custom.url"
        assert client.wallet == "0xwallet"
        assert client.timeout == 60.0
        assert client.retry_count == 5


class TestListJobs:
    """Test list_jobs method."""

    @pytest.mark.asyncio
    async def test_list_jobs_success(self, client, mock_job_data):
        """Test successful job listing."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"jobs": [mock_job_data, mock_job_data]}
            
            jobs = await client.list_jobs()
            
            assert len(jobs) == 2
            assert all(isinstance(job, Job) for job in jobs)
            assert jobs[0].id == "job_test123"
            assert jobs[0].reward_rtc == 10.0

    @pytest.mark.asyncio
    async def test_list_jobs_with_status_filter(self, client):
        """Test job listing with status filter."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = {"jobs": []}
            
            await client.list_jobs(status=JobStatus.OPEN)
            
            mock_request.assert_called_once_with(
                "GET", "/agent/jobs", params={"status": "open"}
            )


class TestPostJob:
    """Test post_job method."""

    @pytest.mark.asyncio
    async def test_post_job_success(self, client, mock_job_data):
        """Test successful job posting."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_job_data
            
            job = await client.post_job(
                title="Test Job",
                category=JobCategory.WRITING,
                reward_rtc=10.0,
                description="Test description",
            )
            
            assert isinstance(job, Job)
            assert job.title == "Test Job"
            assert job.reward_rtc == 10.0

    @pytest.mark.asyncio
    async def test_post_job_no_wallet(self, client):
        """Test job posting without wallet raises error."""
        client.wallet = None
        
        with pytest.raises(ValueError, match="poster_wallet must be provided"):
            await client.post_job(
                title="Test",
                category=JobCategory.WRITING,
                reward_rtc=10.0,
            )


class TestClaimJob:
    """Test claim_job method."""

    @pytest.mark.asyncio
    async def test_claim_job_success(self, client):
        """Test successful job claim."""
        claim_data = {
            "job_id": "job_test123",
            "worker_wallet": "0x1234567890abcdef",
            "claimed_at": datetime.now().isoformat(),
            "status": "claimed",
        }
        
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = claim_data
            
            claim = await client.claim_job(job_id="job_test123")
            
            assert claim.job_id == "job_test123"
            assert claim.status == "claimed"

    @pytest.mark.asyncio
    async def test_claim_job_already_claimed(self, client):
        """Test claiming already claimed job."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.side_effect = AlreadyClaimedError(job_id="job_test123")
            
            with pytest.raises(AlreadyClaimedError):
                await client.claim_job(job_id="job_test123")


class TestGetReputation:
    """Test get_reputation method."""

    @pytest.mark.asyncio
    async def test_get_reputation_success(self, client, mock_reputation_data):
        """Test successful reputation retrieval."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_reputation_data
            
            rep = await client.get_reputation()
            
            assert isinstance(rep, Reputation)
            assert rep.trust_score == 85
            assert rep.trust_level == "established"

    @pytest.mark.asyncio
    async def test_get_reputation_custom_wallet(self, client, mock_reputation_data):
        """Test reputation for custom wallet."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_reputation_data
            
            await client.get_reputation(wallet="0xcustomwallet")
            
            mock_request.assert_called_once_with("GET", "/agent/reputation/0xcustomwallet")


class TestGetStats:
    """Test get_stats method."""

    @pytest.mark.asyncio
    async def test_get_stats_success(self, client, mock_stats_data):
        """Test successful stats retrieval."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.return_value = mock_stats_data
            
            stats = await client.get_stats()
            
            assert isinstance(stats, MarketplaceStats)
            assert stats.total_jobs == 50
            assert stats.active_agents == 20


class TestErrorHandling:
    """Test error handling."""

    @pytest.mark.asyncio
    async def test_job_not_found(self, client):
        """Test JobNotFoundError handling."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.side_effect = JobNotFoundError(job_id="invalid_id")
            
            with pytest.raises(JobNotFoundError) as exc_info:
                await client.get_job("invalid_id")
            
            assert exc_info.value.job_id == "invalid_id"

    @pytest.mark.asyncio
    async def test_api_error(self, client):
        """Test generic APIError handling."""
        with patch.object(client, "_request", new_callable=AsyncMock) as mock_request:
            mock_request.side_effect = APIError(
                message="Server error",
                status_code=500,
            )
            
            with pytest.raises(APIError) as exc_info:
                await client.list_jobs()
            
            assert exc_info.value.status_code == 500


class TestContextManager:
    """Test async context manager."""

    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager usage."""
        async with AgentEconomyClient() as client:
            assert client._client is not None
            assert not client._client.is_closed
        
        # Client should be closed after context
        assert client._client.is_closed


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
