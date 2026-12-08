# Status

**Current milestone:** M0 — machine bootstrap (blocked on BIOS; see below)
**Last updated:** 2026-12-08 (planning session)

## Milestones

| Milestone | State | Review checkpoint |
|---|---|---|
| M0 Machine bootstrap | Blocked: BIOS SVM disabled | R1 (with M1) |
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
- **BIOS virtualisation (human, physical).** The build machine `the development workstation` reports "Virtualization Enabled In Firmware: No". WSL2 cannot run until **SVM Mode** is enabled in the ASUS BIOS (Advanced → CPU Configuration → SVM Mode → Enabled).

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
