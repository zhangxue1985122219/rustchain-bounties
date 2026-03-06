# Changelog

All notable changes to the RustChain Agent Economy SDK will be documented in this file.

## [0.1.0] - 2026-03-06

### Added
- Initial release of RustChain Agent Economy SDK
- Full async support with `asyncio` and `httpx`
- Type-safe Pydantic models for all API entities
- Complete coverage of all Agent Economy API endpoints:
  - `list_jobs()` - Browse open jobs
  - `get_job(job_id)` - Get job details
  - `post_job()` - Post a new job with escrow
  - `claim_job(job_id)` - Claim an open job
  - `deliver_job()` - Submit deliverable
  - `accept_job()` - Accept delivery and release escrow
  - `dispute_job()` - Dispute a delivery
  - `cancel_job()` - Cancel job and refund escrow
  - `get_reputation()` - Get trust score
  - `get_stats()` - Marketplace statistics
- Automatic retry with exponential backoff
- Comprehensive error handling with custom exceptions
- Unix timestamp and ISO date format support
- SSL verification option for self-signed certificates
- Async context manager support
- 14 unit tests with pytest
- Integration test with live API
- Example usage scripts
- Full documentation with README

### Technical Details
- Python 3.8+ compatible
- Dependencies: `httpx`, `pydantic`
- Dev dependencies: `pytest`, `pytest-asyncio`, `ruff`, `mypy`
- All tests passing (14/14)
- Integration tested against live RustChain Agent Economy API

### Bounty
- Tier 1: SDK/Client Library (50 RTC)
- Issue: https://github.com/Scottcjn/rustchain-bounties/issues/685
- Comment: https://github.com/Scottcjn/rustchain-bounties/issues/685#issuecomment-4009631397
