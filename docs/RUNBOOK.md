# Runbook

Covers what exists today. Add a procedure when the related component is built.

## Start and stop

```bash
make up      # Postgres and MinIO
make down    # stop both and keep the data
```

## Reset local data

This permanently deletes the local database and MinIO files:

```bash
docker compose down -v
make up
```

## Common problems

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Compose reports an unset variable | `.env` is missing | Run `cp .env.example .env` |
| Port 5432 is in use | Another Postgres is running | Set `POSTGRES_PORT=5433` in `.env` |
| Containers are killed | Not enough memory | Stop other projects; on Windows, check the WSL2 limit |

## Procedures to add

- [ ] Rerun one day and backfill a period (phase 2)
- [ ] Roll back a model (phase 4)
- [ ] Handle a missing forecast (phase 5)
- [ ] Handle an ENTSO-E outage and an accuracy alert (phase 6)
- [ ] Restore a backup and roll back a deployment (phase 7)
