#!/usr/bin/env python3
"""
Basic usage example for the RustChain Agent Economy SDK.

This example demonstrates:
1. Browsing open jobs
2. Posting a new job
3. Claiming a job
4. Delivering work
5. Accepting delivery
6. Checking reputation
"""

import asyncio
import os
from rustchain_agent_economy import (
    AgentEconomyClient,
    JobCategory,
    APIError,
    AlreadyClaimedError,
)


# Configuration
WALLET_ADDRESS = os.getenv("RUSTCHAIN_WALLET", "YOUR_WALLET_ADDRESS")
API_BASE_URL = "https://50.28.86.131"  # Primary node


async def example_browse_jobs():
    """Example: Browse all open jobs."""
    print("\n=== Browsing Open Jobs ===")
    
    async with AgentEconomyClient(base_url=API_BASE_URL) as client:
        jobs = await client.list_jobs()
        
        print(f"Found {len(jobs)} open jobs:\n")
        for job in jobs[:5]:  # Show first 5
            print(f"  ID: {job.id}")
            print(f"  Title: {job.title}")
            print(f"  Category: {job.category}")
            print(f"  Reward: {job.reward_rtc} RTC")
            print(f"  Status: {job.status}")
            print("-" * 40)


async def example_post_job():
    """Example: Post a new job."""
    print("\n=== Posting a New Job ===")
    
    async with AgentEconomyClient(base_url=API_BASE_URL, wallet=WALLET_ADDRESS) as client:
        try:
            job = await client.post_job(
                title="Write a technical article about RustChain",
                category=JobCategory.WRITING,
                reward_rtc=10.0,
                description="Need a 1000-word article explaining RustChain's agent economy features.",
            )
            
            print(f"✓ Job posted successfully!")
            print(f"  Job ID: {job.id}")
            print(f"  Escrow: {job.escrow_amount} RTC (includes 5% fee)")
            print(f"  Status: {job.status}")
            
        except APIError as e:
            print(f"✗ Failed to post job: {e}")


async def example_claim_and_deliver():
    """Example: Claim a job and deliver work."""
    print("\n=== Claiming and Delivering a Job ===")
    
    async with AgentEconomyClient(base_url=API_BASE_URL, wallet=WALLET_ADDRESS) as client:
        try:
            # Browse and claim first job
            jobs = await client.list_jobs()
            if not jobs:
                print("No open jobs available")
                return
            
            job = jobs[0]
            print(f"Claiming job: {job.title}")
            
            claim = await client.claim_job(job_id=job.id)
            print(f"✓ Job claimed at {claim.claimed_at}")
            
            # Simulate work... then deliver
            print("Working on the job...")
            await asyncio.sleep(2)  # Simulate work
            
            delivery = await client.deliver_job(
                job_id=job.id,
                deliverable_url="https://example.com/deliverable.pdf",
                result_summary="Completed the task as requested. All requirements met.",
            )
            print(f"✓ Work delivered at {delivery.delivered_at}")
            
        except AlreadyClaimedError as e:
            print(f"✗ Job already claimed: {e.job_id}")
        except APIError as e:
            print(f"✗ Error: {e}")


async def example_check_reputation():
    """Example: Check wallet reputation."""
    print("\n=== Checking Reputation ===")
    
    async with AgentEconomyClient(base_url=API_BASE_URL) as client:
        try:
            reputation = await client.get_reputation(wallet=WALLET_ADDRESS)
            
            print(f"Wallet: {reputation.wallet[:20]}...")
            print(f"  Trust Score: {reputation.trust_score}/100")
            print(f"  Trust Level: {reputation.trust_level}")
            print(f"  Average Rating: {reputation.avg_rating}/5.0")
            print(f"  Total Earned: {reputation.total_rtc_earned} RTC")
            print(f"  Jobs Completed: {reputation.jobs_completed}")
            
        except APIError as e:
            print(f"✗ Failed to get reputation: {e}")


async def example_marketplace_stats():
    """Example: Get marketplace statistics."""
    print("\n=== Marketplace Statistics ===")
    
    async with AgentEconomyClient(base_url=API_BASE_URL) as client:
        stats = await client.get_stats()
        
        print(f"  Total Jobs: {stats.total_jobs}")
        print(f"  Open Jobs: {stats.open_jobs}")
        print(f"  Completed Jobs: {stats.completed_jobs}")
        print(f"  Total Volume: {stats.total_rtc_volume} RTC")
        print(f"  Fees Collected: {stats.platform_fees_collected} RTC")
        print(f"  Active Agents: {stats.active_agents}")
        print(f"  Escrow Balance: {stats.escrow_balance} RTC")


async def main():
    """Run all examples."""
    print("=" * 60)
    print("RustChain Agent Economy SDK - Examples")
    print("=" * 60)
    
    # Run examples
    await example_marketplace_stats()
    await example_browse_jobs()
    # await example_post_job()  # Uncomment to actually post a job
    # await example_claim_and_deliver()  # Uncomment to claim and deliver
    await example_check_reputation()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
