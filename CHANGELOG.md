# Changelog

All notable changes to the midjargon project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.3.0] - 2026-12-20

- Preserve literal CLI prompts, including bare alternatives, and expand nested
  groups without losing escaped commas or braces.
- Keep valid options around incomplete groups in the flat parser. Reject
  non-finite numeric values and report unsupported typed model versions.
- Preserve leading images, versions, explicit defaults, personalization,
  exclusions, flags and repeated references when rendering prompts.
  Include image URLs and weights in variant JSON.

## [2.2.7] - 2026-12-20

- Restored the importable core converter and public exports. The CLI and
  library now share conversion code.
- Aligned tests with the existing string-based references, preserved unknown
  options and weighted text. Removed duplicate parser files and old snapshots.
- Removed unused network client and Box dependencies. Package metadata now
  agrees with the MIT license shipped since 1.0.0.
- Replaced obsolete plans and generated logs with a parser guide, executable
  examples and a build that fails on lint or test errors.

## [2.2.6] - 2026-12-20

### Fixed

- Flat prompt parsing preserves repeated `--sref` and `--cref` values in order.
  References survive `--raw`, multi-word `--no` exclusions and prompts where
  the parameters follow an image URL directly.

## Earlier maintenance

### Added

- Comprehensive documentation in README.md detailing all features and usage
- Pre-commit hooks configuration for code quality enforcement
- Full test suite coverage for core functionality
- GitHub Actions workflows for CI/CD (push.yml and release.yml)
- Devcontainer configuration for consistent development environments
- Examples directory with basic usage demonstrations
- Detailed error tracking in ERRORS.txt
- Support for multiple AI engine formats (Midjourney and Fal.ai)

### Changed

- Major refactoring of codebase structure with improved organization
- Enhanced parameter parsing with better validation and type safety
- Improved permutation engine with support for nested groups and escaped characters
- Better error handling with descriptive error messages throughout

### Fixed

- Multiple linting issues identified by ruff
- Type safety improvements across all modules
- Parameter validation edge cases
- Permutation handling for complex nested structures

## [2.2.0] - 2024-12-28

### Added

- Initial stable release with core functionality
- Midjourney prompt parsing capabilities
- CLI interface with json, mj, fal, and perm commands
- Pydantic models for type-safe operations
- Support for image URL extraction and validation
- Weight parsing for multi-prompt handling
- Parameter conversion for different AI engines

## Previous Versions

The project underwent rapid development with versions 1.5.0 through 1.8.1, focusing on:

- Core parsing engine implementation
- CLI tool development
- Testing framework setup
- Documentation improvements
- Bug fixes and stability improvements

[2.2.0]: https://github.com/twardoch/midjargon/releases/tag/v2.2.0
[unreleased]: https://github.com/twardoch/midjargon/compare/v2.3.0...HEAD
