# Model card

**Status:** template. No model has been trained. Fill in from a real MLflow run.

| Field | Value |
| --- | --- |
| Model version | |
| MLflow run | |
| Git commit | |
| Country | |
| Training period | |
| Holdout period | |
| Features | |

## Intended use

Day-ahead hourly demand forecasts for demonstration. Not for grid operation or trading.

## Holdout results

| Forecast | MAE (MW) | MAPE (%) |
| --- | --- | --- |
| LightGBM | | |
| Seasonal naive | | |
| Official day-ahead | | |

Also report error by hour, weekday and holiday.

## Known limitations

- Weather input is a 48-hour-ahead forecast from a few cities.
- Holidays are rare in the training data, so their error may be higher.
- The official forecast may be issued later and use fresher information.
