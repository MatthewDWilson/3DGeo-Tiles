# Status

**Current milestone:** M0 — machine bootstrap (waiting on one Windows reboot; see below)
**Last updated:** 2026-12-09 (planning session)

## Milestones

| Milestone | State | Review checkpoint |
|---|---|---|
| M0 Machine bootstrap | In progress: needs a Windows reboot before Ubuntu can be registered | R1 (with M1) |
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
- **Windows reboot.** After the WSL package was installed, Windows reports a pending reboot (CBS `RebootPending`), and `wsl --install -d Ubuntu-24.04` won't register the distribution until the machine restarts. An interactive RDP session was active at the time, so the agent did not reboot without asking.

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
