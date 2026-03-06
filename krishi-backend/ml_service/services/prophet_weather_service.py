"""
Weather trend prediction using Prophet (Meta).
Enhances Open-Meteo API data with ML-based rainfall/temperature forecasting.
"""
from typing import Dict, Any, List
from datetime import datetime, timedelta

def forecast_weather_trends(
    daily_temps: List[float],
    daily_precip: List[float],
    dates: List[str],
    forecast_days: int = 5,
) -> Dict[str, Any]:
    """
    Use Prophet to forecast temperature and rainfall trends.
    If Prophet not available, returns simple linear extrapolation.
    """
    try:
        import pandas as pd
        from prophet import Prophet
    except ImportError:
        return _simple_forecast(daily_temps, daily_precip, forecast_days)

    if len(daily_temps) < 3 or len(daily_precip) < 3:
        return _simple_forecast(daily_temps, daily_precip, forecast_days)

    try:
        df_temp = pd.DataFrame({"ds": dates, "y": daily_temps})
        df_precip = pd.DataFrame({"ds": dates, "y": daily_precip})

        m_temp = Prophet(daily_seasonality=True)
        m_temp.fit(df_temp)
        future = m_temp.make_future_dataframe(periods=forecast_days)
        temp_forecast = m_temp.predict(future)

        m_precip = Prophet(daily_seasonality=True)
        m_precip.fit(df_precip)
        precip_forecast = m_precip.predict(future)

        return {
            "temp_forecast": temp_forecast["yhat"].tail(forecast_days).tolist(),
            "precip_forecast": [max(0, x) for x in precip_forecast["yhat"].tail(forecast_days).tolist()],
            "source": "prophet",
        }
    except Exception:
        return _simple_forecast(daily_temps, daily_precip, forecast_days)


def _simple_forecast(
    temps: List[float],
    precip: List[float],
    days: int,
) -> Dict[str, Any]:
    """Fallback: average of recent values."""
    t_avg = sum(temps[-5:]) / min(5, len(temps)) if temps else 25
    p_avg = sum(precip[-5:]) / min(5, len(precip)) if precip else 0
    return {
        "temp_forecast": [t_avg] * days,
        "precip_forecast": [max(0, p_avg)] * days,
        "source": "simple",
    }
