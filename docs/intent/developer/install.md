---
covers:
  - install.sh
  - install.ps1
  - compose.yaml
  - compose.windows.yaml
  - docker/
  - Local Image Studio.command
  - Local Image Studio.cmd
verified: 2026-12-19
code-hash: 2cc1c1d8af54
---
# Install and phone

## Summary

One installer per platform: `install.sh` on a Mac or Linux, `install.ps1` on
Windows (Docker Desktop with WSL 2), or `docker compose` on Linux. Double-click
launchers start it. The phone installs it like an app over the home Wi-Fi with
HTTPS, using a home certificate authority made on the computer. Android shares
photos to it from the gallery, an iPhone through a Shortcut, and the library can
be browsed offline away from home. Guides: [Mac](../../install-mac.md),
[Windows](../../install-windows.md), [Docker](../../install-docker.md),
[Linux](../../install-linux.md), [phone](../../phone.md).

## Decisions

- **INS-1 · Home network only: ports 7878 and 7443 must never be exposed to the
  internet; a random six-digit PIN, rate-limited sign-in, cross-origin changes
  rejected.** — `unknown` ([architecture.md](../../architecture.md))
- **INS-2 · The home CA is name-constrained to `.local` names, `localhost` and
  private IP ranges; its key stays in `runtime/home-ca/`; once HTTPS is set up,
  plain HTTP shows other devices only the setup page, so the PIN never crosses
  the network unencrypted.** — `unknown`
- **INS-3 · Where things run: launchd on a Mac, systemd user services on Linux,
  containers with Docker; Docker on a Mac can't use the Apple GPU, so the engine
  stays a launchd service there.** — `unknown`
- **INS-4 · The installed phone app keeps working with the library away from
  home (offline browsing).** — `unknown` 2026-10-29

## History

- 2026-11-05 · Windows setup with Docker Desktop and WSL 2.
- 2026-10-30 · Ubuntu CUDA deployment with Docker Desktop controls; phone installation checks fixed.
