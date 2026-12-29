# Instructions for coding assistants

Read `docs/SPECIFICATION.md` before changing behaviour and `docs/ROADMAP.md` to find the current phase.

## Working rules

- Work on one roadmap task at a time. Do not build later phases early or create empty placeholder modules.
- Explain the approach before a large change. The owner must be able to defend every decision in an interview.
- If the code and the specification disagree, say so and ask. Do not change either silently.
- Tick a roadmap task only after its check passes.
- Never invent metrics, results or data. Leave a result blank until a real run produces it.

## Commands

```bash
make setup              # install dependencies
make lint               # ruff check and format check
make format             # apply fixes
make test               # unit tests
make up                 # Postgres and MinIO
```

Run `make lint` and `make test` before calling a task finished.

## Rules that must not be broken

1. **No leakage.** A feature may use only information available when the forecast is issued (08:00 local time, the day before).
   - No demand lag shorter than 48 hours.
   - Weather comes from `_previous_day2` in both training and prediction.
   - The official forecast is a benchmark, never a feature.
2. **UTC in storage.** Use timezone-aware datetimes. Calendar features use the country's local time.
3. **Days are not always 24 hours.** A local day has 23 or 25 when clocks change; compute its length from the time zone.
4. **Writes are idempotent.** Upsert on the primary key; rerunning a date must not add rows.
5. **Raw files are append-only.** Never edit or overwrite files in the S3 raw layer.
6. **Splits are chronological.** Never shuffle time series data.
7. **The API is read-only.** It does not load models or call Airflow.

## Code conventions

- Application logic lives in `src/forecasting`. DAG files only schedule it.
- Every pipeline step can run from the command line without Airflow.
- Add a dependency only in the phase that first needs it.
- Settings come from `forecasting.config`. Do not read environment variables elsewhere.
- SQL uses bound parameters, never string formatting with input values.
- Unit tests make no network calls; use small saved responses in `tests/fixtures`.
- Never commit `.env`, tokens or downloaded data.
