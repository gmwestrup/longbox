# Releasing

Releases are automatic. Pushing a new version number to `main` is the whole process. You never create tags or releases by hand.

## One-time setup

1. On github.com open the repository, then **Settings → Actions → General**.
2. Under **Workflow permissions** choose **Read and write permissions** and click **Save**.

## Making a release

1. Open `CHANGELOG.md` and write your notes under `## [Unreleased]` (use `### Added`, `### Changed`, `### Fixed`).
2. In GitHub Desktop choose **Repository → Open in Command Prompt** and run:

   ```
   python tools/bump_version.py X.Y.Z
   ```

   This updates `VERSION`, `__version__` in both editions, the README version badge, turns the Unreleased notes into a dated `[X.Y.Z]` section and fixes the links at the bottom of the changelog. It stops with a message if there are no notes or the version is not higher than the current one.
3. In GitHub Desktop review the changes, write a summary such as `Release X.Y.Z`, click **Commit to main**, then **Push origin**.
4. On github.com open the **Actions** tab and watch the **Release** run, then check **Releases**.

Version rules: `X.Y.Z` — raise Z for fixes, Y for new features, X for breaking changes.

## What the workflows check and do

**CI** (`ci.yml`, on every push to `main` and every pull request):
- byte-compiles the code and runs `tests/test_smoke.py` on Python 3.10 and 3.12
- validates every workflow file as YAML
- checks that `VERSION`, both editions and the README badge all show the same version
- checks `CHANGELOG.md` has a section for that version

**Release** (`release.yml`, when `VERSION` or either edition changes on `main`, or when started by hand):
- reads the version from every location and fails if they differ or are not `X.Y.Z`
- stops quietly if release `vX.Y.Z` or its tag already exists (so re-runs are safe)
- runs the smoke test
- takes the release notes from the changelog section (fails if it is missing)
- builds `longbox-vX.Y.Z.zip`, `longbox-docker-vX.Y.Z.zip` and `longbox-windows-vX.Y.Z.zip`, each opening into a folder named `longbox`
- creates the GitHub release and tag `vX.Y.Z`
- builds `Longbox-vX.Y.Z-windows.exe` on a Windows runner (PyInstaller) and attaches it to the release a few minutes later
- starts **Docker publish** for the new tag

**Docker publish** (`docker-publish.yml`): builds `docker/Dockerfile` for linux/amd64 and linux/arm64 and pushes `ghcr.io/gmwestrup/longbox` with tags `latest`, `X.Y.Z` and `X.Y`. It also runs when `docker/**` changes on `main` (tag `latest`).

After the **first** Docker publish, make the image public: github.com → your profile → **Packages** → **longbox** → **Package settings** → **Danger Zone → Change visibility → Public**.

## If a run fails

A failed Release run publishes nothing, so it is safe to fix and try again.

1. Open the failed run in the **Actions** tab and read the red step. Typical causes: the version spots disagree (re-run `bump_version.py`), the changelog section is missing, or a test failed.
2. Fix the problem and commit and push to `main`. If the version file was part of the push, the Release workflow starts again by itself.
3. If nothing needed fixing (a temporary GitHub problem), open the run and click **Re-run all jobs**, or go to **Actions → Release → Run workflow**.
4. If the release exists but the `.exe` is missing, open the **Build Windows exe** job in the Release run and read the error. The exe cannot be re-run on its own once the release exists: fix the problem and release the next version, or build it by hand with `pip install -r requirements.txt pyinstaller` then `pyinstaller --onefile --name Longbox --icon windows/longbox.ico windows/Longbox.pyw` and attach it on the release page.
5. If the release exists but the Docker image is missing, go to **Actions → Docker publish → Run workflow** and choose the tag `vX.Y.Z` as the branch/tag.
6. "Resource not accessible by integration" means step 2 of the one-time setup was not done.

Never delete and re-create a published tag. If a released version is bad, fix it and release the next version.
