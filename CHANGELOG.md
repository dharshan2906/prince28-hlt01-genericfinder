@'
# Changelog

All notable changes to GenericFinder are documented here.

## [1.0.0] - 2026-11-26

### Added
- FastAPI backend foundation.
- PostgreSQL and Redis integration.
- Document ingestion and corpus parsing.
- Retrieval and evaluation pipeline.
- Automated tests and code quality checks.

### Improved
- Documentation and project structure.
- Configuration and environment management.
- Retrieval evaluation and scope guard tests.
'@ | Set-Content CHANGELOG.md



# Changelog

All notable changes to GenericFinder are documented here.

## [Unreleased]

### Added
- Daily development precheck script in `dev/start-day.ps1`.
- Development workflow documentation in `dev/README.md`.
- Medicine Golden Test Suite in `eval/medicine_golden_set.jsonl`.
- Automated golden test runner in `tests/unit/test_medicine_golden.py`.
- Initial exact generic medicine matching functionality.

### Testing
- Added medicine matching test cases.
- Verified exact match, wrong strength, wrong ingredient, missing strength, and dosage form scenarios.
