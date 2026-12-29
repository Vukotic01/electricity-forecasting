# 0003: Train on weather forecasts, not measurements

**Status:** accepted, pending the phase 1 availability check · 29 December 2026

## Context

At 08:00 only a forecast of tomorrow's weather exists. Training on measurements would make test results look better than real performance. A forecast made 24 hours ahead also fails: for hours after 08:00 tomorrow, it is not available yet.

## Decision

Use Open-Meteo `_previous_day2` values, predicted 48 hours ahead, for training and prediction.

## Consequences

- Training and production inputs match, and no future information is used.
- The weather is less accurate than the freshest forecast. A later version may store its own 08:00 forecasts.
- Most weather models are archived only from January 2024, which limits the training history.
