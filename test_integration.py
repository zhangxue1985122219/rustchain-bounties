#!/usr/bin/env python3
"""Quick integration test with the live API."""

import asyncio
import json
from rustchain_agent_economy import AgentEconomyClient


async def main():
    # Use verify_ssl=False for self-signed certificates on RustChain nodes
    client = AgentEconomyClient(verify_ssl=False)
    try:
        # Test marketplace stats
        stats = await client.get_stats()
        print("[OK] Connected to API!")
        print(f"  Total jobs: {stats.total_jobs}")
        print(f"  Open jobs: {stats.open_jobs}")
        print(f"  Active agents: {stats.active_agents}")
        print(f"  Total volume: {stats.total_rtc_volume} RTC")
        
        # Test list jobs - debug raw response
        raw_data = await client._request("GET", "/agent/jobs")
        print(f"\n[OK] Raw jobs response: {json.dumps(raw_data, indent=2)[:500]}...")
        
        jobs = await client.list_jobs()
        print(f"\n[OK] Found {len(jobs)} open jobs")
        if jobs:
            print(f"  First job: {jobs[0].title} ({jobs[0].reward_rtc} RTC)")
        
        print("\n[PASS] Integration test passed!")
    except Exception as e:
        print(f"[FAIL] Integration test failed: {e}")
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
