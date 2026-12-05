<!-- markdownlint-disable-file MD024 -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - dd.mm.yyyy

### Added

### Changed

### Deprecated

### Removed

### Fixed

### Security

## [0.1.1] - 05.12.2026

### Added

- Codex hook example for PowerShell with an absolute Python executable path.
- Troubleshooting guidance for Codex hook trust, configuration, and Windows executable quoting.
- Tests for confirmed Discord delivery, preserved webhook query parameters, network failures, and missing or empty
  responses.

### Changed

- Document delivery confirmation and how to check the webhook's destination channel.

### Fixed

- Require Discord to confirm a saved message before reporting successful notification delivery.
- Return a nonzero exit code when delivery fails so hook runners can report the error.

## [0.1.0] - 01.12.2026

### Added

- Initial release with Discord notifications for Claude Code and OpenAI Codex.
