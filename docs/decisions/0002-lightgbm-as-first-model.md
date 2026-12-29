# 0002: LightGBM as the first model

**Status:** accepted · 29 December 2026

## Context

The inputs are a small table of lags, weather and calendar values. Training must run on a CPU.

## Decision

Use one LightGBM regression model and compare it with a seasonal naive baseline.

## Consequences

- Training is fast, and nonlinear effects such as heating and cooling need no manual formulas.
- Tree models do not extrapolate well beyond values seen in training, so record demand may be underestimated.
- A more complex model must beat LightGBM on the same holdout.
