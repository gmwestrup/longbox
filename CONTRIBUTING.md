# Contributing to Longbox

Thanks for helping. Longbox is deliberately small: one Python file, one SQLite database, no accounts. Changes that keep it that way are the easiest to accept.

## Hard invariants

These are not up for negotiation. A pull request that breaks one will be closed.

1. **The library is read-only.** Longbox never renames, edits, moves or deletes the user's comic and magazine files. All writes go to the data folder (`longbox.db`, `covers/`, `config.json`).
2. **One source file, two editions.** `docker/longbox.py` and `windows/Longbox.pyw` must stay **byte-identical**. Edit `docker/longbox.py`, then copy it over `windows/Longbox.pyw`. The tests check this.
3. **The server makes no outbound network calls.** No telemetry, update checks or cloud lookups.
4. **Python 3.9 compatible.** CI runs 3.9 and 3.12.
5. **Required dependencies stay at Flask and Pillow.** Anything else must be optional and the app must start without it.
6. **No login system is added casually.** Longbox is single-user and meant for a trusted network. Authentication proposals need an issue and discussion first.
7. **No personal data in the repository.** No real paths, hostnames, IP addresses, names, e-mails or library contents in code, docs, tests, screenshots or issues.

## Setting up

```
git clone https://github.com/gmwestrup/longbox.git
cd longbox
pip install -r requirements.txt
python tests/test_smoke.py
```

To run the app from source: `python docker/longbox.py` (set `LONGBOX_DATA` to a scratch folder if you do not want `.longbox` created in your home folder).

## Before you open a pull request

- Run `python tests/test_smoke.py`. It must pass.
- Add or update a test for any change to file-name parsing, numbering, gap detection or archive reading.
- Add a line under `## [Unreleased]` in `CHANGELOG.md`.
- Do **not** change the version number. Maintainers do that with `tools/bump_version.py` when releasing.
- Keep the change focused. One fix or feature per pull request.

## What NOT to send

- Your real library, file names, ComicInfo.xml files or screenshots that show them. When reporting a parsing problem, **invent or anonymize** the names (for example `Series #012 (2020).cbz`).
- Logs, databases or config files from your machine.
- Copyrighted comic pages or covers. Test archives are generated in code.
- Large reformatting or renaming with no functional change.
- Features that need an internet service or an account.

## Reporting problems

Use the issue templates. For a file that is parsed or grouped wrongly, use "Parser problem / wrong match" and give anonymized examples. For security issues, read [SECURITY.md](SECURITY.md) first.
