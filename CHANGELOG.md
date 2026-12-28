# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- CI now tests on Python 3.10 and 3.12 (was 3.9 and 3.12).

## [2.0.0] - 2026-12-26

First public release. It includes everything from the earlier prototype.

### Added

- Cover-grid library with Comics and Magazines sections, per-series shelves and
  read/unread state, search, and one-click rescan.
- Page-by-page web reader with keyboard, click-zone and swipe controls, a page
  slider and next-page preloading.
- Reading progress with a Continue Reading shelf, an Up Next shelf, a Resume
  button, and mark-series-read/unread.
- Two-page spread mode (covers and landscape double pages show alone) and
  right-to-left manga mode, both remembered per series, plus fit-width mode.
- Missing-issue detection on each series page.
- Library sort (A-Z, recently added, most unread), an unread-only filter, and
  library totals.
- OPDS 1.2 catalog at `/opds` for Mihon/Tachiyomi, KOReader, Panels, Chunky and
  other OPDS readers.
- `.cbz` support, plus optional `.cbr` (rarfile and a RAR tool) and `.pdf`
  (PyMuPDF) support.
- Background cover generation after every scan.
- `version` field in `/api/state` and the version in the startup banner.
- Color picker (Colors button in the header): five presets plus custom accent and
  title-shadow colors, remembered per browser, with automatic dark/light text on
  the accent color.
- Logo and app icon: `assets/logo.svg`, `assets/icon.svg`, a browser tab icon at
  `/favicon.svg`, and `windows/longbox.ico` for the Windows program.
- Single-file Windows program `Longbox-vX.Y.Z-windows.exe` (PyInstaller), built
  and attached to each release automatically.
- Project tooling: smoke tests, `tools/bump_version.py`,
  `tools/changelog_section.py`, CI, automatic GitHub releases, and a multi-arch
  Docker image published to GitHub Container Registry.

### Changed

- Repository layout: the Docker edition lives in `docker/` and the Windows
  edition in `windows/`. Both use the same source file, kept byte-identical.
- Example paths and placeholders in the code and docs no longer use real-looking
  paths.

### Fixed

- The Rescan button failed with "Request failed" because the page sent a GET to a
  POST-only endpoint.
- A failure while scanning could stop the scan silently and leave the screen on
  "Scanning". Bad files are now skipped, the scan always finishes, and the log
  reports how many files were found and indexed.
- The archive page-list cache was keyed on the file path only, so replacing a
  file in place could keep serving the old page list until restart. It is now
  keyed on path and modification time.

[Unreleased]: https://github.com/gmwestrup/longbox/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/gmwestrup/longbox/releases/tag/v2.0.0
