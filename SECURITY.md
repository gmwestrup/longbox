# Security

## What Longbox changes on your computer

- **Your library: nothing.** Longbox only reads `.cbz`, `.cbr` and `.pdf` files. It does not rename, edit, move or delete them.
- **Its own data folder: yes.** It creates and updates `longbox.db` (plus `longbox.db-wal` and `longbox.db-shm`), a `covers/` folder of thumbnails, and on Windows a small `config.json` holding the library path. Windows default location: `.longbox` in your user folder (override with `LONGBOX_DATA`). Docker: `/config`.
- **Network.** The server makes no outbound calls. It listens on a port (default 8767). Your web browser loads the page font from Google Fonts.

## Known limits (by design)

- **No login.** Anyone who can reach the port can browse and read your whole library, change reading progress, and (on Windows) change which folder is the library.
- **The Docker edition listens on all interfaces.** It has to, so other devices can reach it.
- **The Windows edition listens on 127.0.0.1 only.** Other devices cannot reach it.
- **Plain HTTP.** Traffic is not encrypted.

## How to reduce risk

1. **Never expose Longbox to the internet.** No router port forwarding, no public tunnel, no public reverse proxy.
2. Keep it on a trusted home network. Use a firewall rule to limit the port to your own devices if your network has guests.
3. For remote access, use a VPN back into your home network, or a reverse proxy that adds authentication and HTTPS.
4. In Docker, mount the library read-only (`:ro`) so even a bug cannot touch your files.
5. Keep Python, Flask, Pillow and optional PyMuPDF/rarfile up to date. Comic archives are untrusted input and image/PDF/RAR libraries have had security fixes in the past.
6. Only add comic files you trust.

## Reporting a vulnerability

Please do not open a public issue for a security problem.

1. Go to the repository's **Security** tab on github.com.
2. Choose **Report a vulnerability** (private vulnerability reporting).
3. Describe what you found and how to reproduce it. Do not include real library contents or personal paths.

If that option is not shown, open a normal issue that says only "I have a security report, please enable private reporting", with no details, and I will respond.

Only the latest release is supported with fixes.
