<p align="center">
  <img src="assets/logo.svg" alt="Longbox logo" width="420">
</p>

# Longbox

[![CI](https://github.com/gmwestrup/longbox/actions/workflows/ci.yml/badge.svg)](https://github.com/gmwestrup/longbox/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Version](https://img.shields.io/badge/version-2.0.0-orange.svg)](CHANGELOG.md)
[![Status: stable](https://img.shields.io/badge/status-stable-brightgreen.svg)](CHANGELOG.md)

**A lean, single-user, self-hosted comic & magazine server — a Komga alternative in one Python file.**

Point Longbox at a folder of `.cbz` / `.cbr` / `.pdf` files and read them in your browser, or in any OPDS reading app. It has a cover grid, a page reader, reading progress and no database to set up.

![Longbox home screen](docs/screenshots/home.png)

## Contents

- [How it fits together](#how-it-fits-together)
- [What it looks like](#what-it-looks-like)
- [Features](#features)
- [Your library layout](#your-library-layout)
- [Install: Windows](#install-windows)
- [Install: Docker](#install-docker)
- [Reading apps (OPDS)](#reading-apps-opds)
- [Safety notes](#safety-notes)
- [How processing works](#how-processing-works)
- [Settings](#settings)
- [Contributing, security, changelog, releasing](#contributing-security-changelog-releasing)
- [License](#license)

## How it fits together

![Workflow: library folder to Longbox to browser and OPDS apps](assets/workflow.svg)

## What it looks like

![Mock of the Longbox UI](assets/ui-mock.svg)

Real screenshots, made from a generated test library:

| Series page | Two-page spread | Landscape reader |
| --- | --- | --- |
| ![Series page](docs/screenshots/series.png) | ![Spread reader](docs/screenshots/reader-spread.png) | ![Landscape reader](docs/screenshots/reader-landscape.png) |

## Features

- Cover grid with **Comics** and **Magazines** sections, search, sort (A–Z, recently added, most unread) and an unread-only filter.
- Page-by-page reader: keyboard, click zones, swipe, page slider, next-page preloading.
- **Two-page spread** mode (covers and landscape double pages show alone) and **right-to-left manga** mode, remembered per series. Fit-width mode.
- Reading progress, a **Continue Reading** shelf, an **Up Next** shelf and a Resume button. Mark a series read or unread.
- **Missing-issue detection** on each series page.
- **OPDS 1.2 catalog** at `/opds` for Mihon/Tachiyomi, KOReader, Panels, Chunky and similar apps.
- `.cbz` out of the box; optional `.cbr` and `.pdf`.
- **Color picker.** The Colors button in the header changes the accent and title colors (five presets or any custom color). The choice is saved in your browser only, and the tab icon and logo follow it.
- One Python file. SQLite database. No accounts, no external services.

## Your library layout

Longbox expects `Section/Series/Issue-file`:

```
library/
├── Comics/
│   └── Saga/
│       ├── Saga #001 (2012).cbz
│       └── Saga #002 (2012).cbz
└── Magazines/
    └── WIRED/
        └── WIRED 2024-01.cbz
```

Issue numbers come from `ComicInfo.xml` if the file has one, otherwise from `#012` in the file name. Magazines use `YYYY-MM`. Other layouts still load; they just sort by name.

## Install: Windows

**Easiest:** download `Longbox-vX.Y.Z-windows.exe` from the [Releases page](https://github.com/gmwestrup/longbox/releases/latest) and double-click it. No Python needed. A console window stays open while Longbox runs; close it to stop. Windows may show a SmartScreen warning because the file is not code-signed. The exe is built by GitHub Actions from the source in this repository.

**From source:** you need [Python 3.9 or newer](https://www.python.org/downloads/) (tick "Add python.exe to PATH" in the installer).

1. Download `longbox-windows-vX.Y.Z.zip` from the [Releases page](https://github.com/gmwestrup/longbox/releases/latest) and extract it. (Or clone this repository and use the `windows` folder.)
2. Open Command Prompt in the extracted folder and install the requirements:

   ```
   pip install -r requirements.txt
   ```

3. Start Longbox:

   ```
   python windows\Longbox.pyw
   ```

   (Double-clicking `Longbox.pyw` also works.) Your browser opens at `http://127.0.0.1:8767`.
4. On first start, type or browse to your library folder, for example `C:\path\to\library`, and press Save. The first scan starts automatically.

Optional extras for `.cbr` and `.pdf`:

```
pip install -r requirements-optional.txt
```

`.cbr` also needs a RAR tool on your PATH (`unrar`; on Windows, put `UnRAR.exe` from rarlab.com in a PATH folder). Longbox checks for `unrar` or `unrar-free`.

The Windows edition listens on `127.0.0.1` only, so other devices cannot reach it.

## Install: Docker

Docker image (Linux amd64 and arm64): `ghcr.io/gmwestrup/longbox`.

1. Copy `docker/docker-compose.yml` to a folder on your server.
2. Edit the two volume lines:
   - `/path/to/library:/library:ro` — your comics and magazines. Keep `:ro`.
   - `/path/to/longbox-config:/config` — where Longbox keeps its database and cover cache.
3. Start it:

   ```
   docker compose up -d
   ```

   (Older installs may use `docker-compose up -d`.)
4. Open `http://<your-server>:8767`. In the Docker edition the library is always `/library`; there is nothing to configure in the browser.

To build the image yourself instead of pulling it, uncomment `build: .` in the compose file and run it from the `docker` folder.

Without Compose:

```
docker run -d --name longbox -p 8767:8767 \
  -v /path/to/library:/library:ro \
  -v /path/to/longbox-config:/config \
  ghcr.io/gmwestrup/longbox:latest
```

## Reading apps (OPDS)

Add a catalog in your reading app with the address:

```
http://<your-server>:8767/opds
```

Longbox prints this address (with `<this-host>` as a placeholder) when it starts. There is no login, so leave the username and password empty.

## Safety notes

- **Your library is only read.** Longbox never renames, edits or deletes your files. In Docker, mount the library with `:ro` so this is enforced.
- Longbox writes only to its own data folder: `longbox.db` (with its `-wal`/`-shm` files), a `covers/` cache, and on Windows `config.json`. Windows default: `.longbox` in your user folder; change it with `LONGBOX_DATA`. Docker: `/config`.
- **There is no login.** Anyone who can reach the port can read your library. **Do not expose Longbox to the internet** (no port forwarding, no public reverse proxy). For remote access use a VPN, or put it behind a reverse proxy that adds authentication.
- The Docker edition listens on all interfaces so your other devices can reach it. Keep the host on a trusted network.
- The server makes no outbound network calls. Your **browser** loads the page font from Google Fonts, so the machine you read on contacts Google when the page opens. Block that and the page still works with a fallback font.
- See [SECURITY.md](SECURITY.md) for more.

## How processing works

1. **Scan.** Longbox walks `Section/Series/` folders for `.cbz`, `.cbr` and `.pdf` files. It reads `ComicInfo.xml` when present and otherwise works out the issue number and date from the file name.
2. **Index.** What it finds goes into a SQLite database in the data folder. Rescans only look at new and changed files.
3. **Covers.** A background job makes a thumbnail of page 1 of each book and caches it in the data folder.
4. **Read.** Pages are pulled straight out of the archive on request; nothing is unpacked to disk. The page list of each file is cached and refreshed when the file's modified time changes.
5. **Progress.** Reading position is saved per book in the database. Mark-as-read and per-series reader settings are saved there too.

## Settings

| Variable | Default | Meaning |
| --- | --- | --- |
| `LONGBOX_PORT` | `8767` | Port to listen on. |
| `LONGBOX_DATA` | `.longbox` in your user folder | Where the database, covers and settings go (Windows edition). |
| `LONGBOX_NO_BROWSER` | unset | Set to `1` to stop the Windows edition opening a browser on start. |
| `LONGBOX_DOCKER` | set by the image | `1` switches to Docker behavior: data in `/config`, library `/library`, listen on all interfaces. |

## Contributing, security, changelog, releasing

- [CONTRIBUTING.md](CONTRIBUTING.md) — how to help and what the project will not accept.
- [SECURITY.md](SECURITY.md) — what Longbox changes on disk and how to report a problem.
- [CHANGELOG.md](CHANGELOG.md) — what changed in each version.
- [RELEASING.md](RELEASING.md) — how releases are made.

## License

[MIT](LICENSE) © 2026 George Westrup
