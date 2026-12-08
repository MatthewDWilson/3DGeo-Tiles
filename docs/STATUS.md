# Status

**Current milestone:** M1 — scaffold, environment, CI (M0 complete 2026-12-09)
**Last updated:** 2026-12-09 (planning session)

## Milestones

| Milestone | State | Review checkpoint |
|---|---|---|
| M0 Machine bootstrap | Done 2026-12-09 | R1 (with M1) |
| M1 Scaffold, environment, CI | Not started | R1 |
| M2 Walking skeleton (Cesium) | Not started | R2 |
| M3 Sources, acquisition, lock, fixtures | Not started | |
| M4 Prepare + canonical features | Not started | |
| M5 Terrain | Not started | |
| M6 Buildings LOD1 + LOD2 | Not started | R3 |
| M7 Transport + water | Not started | |
| M8 Vegetation | Not started | |
| M9 Style, companion, QA, POC acceptance | Not started | R4 (sign-off) |
| M10 Quality and scale | Not started | |
| M11 Standalone API | Not started | |
| M12 EDDIE v5 plugin | Not started | R5 |

## Blocked
- Nothing.

## Facts recorded
- `aoi.geojson` sha256: `4044bccaaf63341336fece6c66781c6259a28299635f7e54a6f87d49271ac2ef`
- **Build machine survey (2026-12-08):**
  - Windows 11 Enterprise 26300; ASUS ROG STRIX B550-F GAMING WIFI II (BIOS 3405)
  - Ryzen 9 5950X 16C/32T, 47.9 GB RAM, RTX 5070, C: 1.6 TB free
  - The SSH session is elevated (local admin)
  - WSL and VirtualMachinePlatform features were disabled at survey time (enabled later the same day; see Log)
  - No Docker, Node, pixi or Claude Code installed
  - Network: direct, no proxy; all required hosts return HTTP 200 with clean TLS

## Log
- 2026-12-08 — The plan was reviewed and written; external facts verified (plan Appendix B). Repository initialised from the planning laptop with the plan, the original design, the Nemotron review, the AOI and the research spikes.
- 2026-12-08 — Enabled the Windows features `Microsoft-Windows-Subsystem-Linux` and `VirtualMachinePlatform` on the build machine over SSH (DISM, no reboot). They take effect at the next reboot. Still waiting on the BIOS SVM setting (dev issue 1; human visit planned for 2026-12-09).
- 2026-12-09 — SVM was enabled in the BIOS (human). The hypervisor is present and the machine booted at 08:25.
- 2026-12-09 — The inbox `wsl.exe` stub won't install over SSH (it just prints "not installed"). Installed the WSL **3.0.5** MSI from github.com/microsoft/WSL instead (sha256 `2313EFC5…25EAA`, Authenticode Valid, Microsoft Corporation). Kernel 6.18.58.1-1.
- 2026-12-09 — Wrote `C:\Users\xxx\.wslconfig` (memory=36GB, processors=24, swap=16GB) and set the WSL default version to 2. Power plan: AC standby and hibernate set to 0 (never).
- 2026-12-09 — `wsl --install -d Ubuntu-24.04 --no-launch --web-download` re-ran DISM for VirtualMachinePlatform and reported "Changes will not be effective until the system is rebooted". No distribution was registered. Waiting for one reboot.
- 2026-12-09 — Rebooted remotely, with the user's agreement, and the machine was back in about 2 minutes. Ubuntu-24.04 installed (WSL 2). Root bootstrap:
  - user `xxx` with passwordless sudo
  - `/etc/wsl.conf` (`systemd=true`, `default=xxx`)
  - `apt upgrade` plus build-essential, git, curl, unzip, jq, tmux, ca-certificates and gh
  - Docker Engine 29.10.1 from Docker's apt repository, with `xxx` in the `docker` group

  User bootstrap: pixi 0.86.0, Claude Code 2.1.339 (native installer, `~/.local/bin` on PATH) and the global git identity (Matt Wilson / noreply). Scripts kept in `~/bootstrap/`.
- 2026-12-09 — Created the Windows scheduled task `3DGeo-WSL-KeepAlive`: at startup and at logon, S4U, it runs `wsl.exe -d Ubuntu-24.04 --exec /bin/sleep infinity`, so the VM stays up with no one logged in. A `tmux` session started over SSH survived the disconnect for over 100 s.
- 2026-12-09 — Agent-side M0 checks, in WSL over SSH:
  - `whoami` xxx; PID 1 systemd; `sudo -n` ok
  - `docker run --rm hello-world` ok, without sudo
  - `pixi --version` 0.86.0; `claude --version` 2.1.339; gh 2.45.0; git 2.43.0
  - `nproc` 24; `free -g` total 35; `df -h ~` 1007G with 953G free
  - Ubuntu 24.04.5 LTS, kernel 6.18.58.1-microsoft-standard-WSL2
  - `nvidia-smi`: RTX 5070, driver 610.88, 12 GB

  Still to do: `gh auth status`, `gh repo view`, the clone and the `.env` check. All are waiting on the human steps.
- 2026-12-09 — Human M0 steps done: a fine-grained PAT (the first one was revoked after exposure and reissued), the Claude Code login in WSL, and `.env`.
- 2026-12-09 — **M0 exit checks all pass**, using `~/bootstrap/access-check.sh` on the build machine. Keys are passed to curl via stdin and scrubbed from the output, and are never printed.
  - GitHub: `gh auth status` shows MatthewDWilson logged in; `gh repo view` shows the private repository, default `main`; `gh auth setup-git` is the credential helper. The clone at `~/src/3dgeo-tiles` is at 9fa6259 and clean, and a push dry-run succeeds. The AOI sha256 matches.
  - `.env`: mode 600, owner xxx. Git ignores it and doesn't track it. `LINZ_DATA_SERVICE_API_KEY` and `LINZ_BASEMAPS_API_KEY` are set; `THREEDGEO_DATA_DIR` is empty (default).
  - LINZ Data Service: WFS GetFeature on layer 101290 over the AOI returns HTTP 200 GeoJSON with features (`building_id`, `capture_method`, …). A bogus key gets HTTP 400.
  - LINZ Basemaps: the WMTSCapabilities request with the key returns HTTP 200. **Basemaps only checks the key's format:** a malformed key gets 400 "API Key Invalid: malformed", but a well-formed made-up `c01…` key gets 200, and tile requests return 200 even with no key. So "key accepted" is the strongest check possible. Code must not treat a Basemaps 200 as proof the key is valid.
  - Anonymous sources:
    - OpenTopography: the listing finds all 20 AOI LAZ tiles; a sample HEAD returns 200 at 8.1 MB.
    - LINZ: the DEM and DSM collections, DEM item `BW24_10000_0402`, and the imagery 0.04 m and 0.25 m collections all return 200.
    - Overture: the STAC `latest` is `2026-11-18.0`; the S3 buildings listing and the Azure mirror both return 200.
    - PROJ: the `cdn.proj.org` geoid grid returns 200 at 5.2 MB.
  - Claude Code 2.1.339: `claude auth status` shows loggedIn true (claude.ai).
