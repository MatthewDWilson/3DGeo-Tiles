# ADR 0010: Sources, secrets and orchestration

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D17, D19, §5.7, §5.8

## Decision
- Buildings from Overture (pinned, cached release); LINZ building outlines optional (needs a key).
- No Celery in core: an in-process stage runner with fingerprinted, restartable stage directories. The API (M11) and EDDIE plugin (M12) wrap the same `run_build()`.
- Secrets only from environment variables, redacted in logs.

## M1 implementation
- The CLI loads the repository `.env` into the process environment at start-up (existing variables win). Only variable **names** are ever returned or shown; `doctor` reports `set`/`unset`. Builds and CI run with no keys.
- structlog has a redaction processor that masks the values of known and `*_KEY`/`*_TOKEN`/`*_SECRET`/`*_PASSWORD` variables. A sentinel test checks log output.
