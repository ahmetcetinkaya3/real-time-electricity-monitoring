import pandas as pd
import numpy as np


def detect_anomalies(df, model="v2", threshold=3):

    df = df.copy()

    # Tarihleri Türkiye saatine dönüştür
    df["date"] = pd.to_datetime(df["date"], utc=True)
    df["date"] = df["date"].dt.tz_convert("Europe/Istanbul")

    df["hour"] = df["date"].dt.hour

    df["day_of_week"] = df["date"].dt.day_of_week

    df["day_type"] = np.where(
        df["day_of_week"] >= 5,
        "Weekend",
        "Weekday"
    )

    # Model seçimi
    if model == "v1":
        group_columns = ["hour"]

    elif model == "v2":
        group_columns = ["hour", "day_type"]

    else:
        raise ValueError("Model v1 veya v2 olmalı.")

    # Grupları oluştur
    groups = df.groupby(group_columns)["consumption_mwh"]

    count = groups.transform("count")
    total = groups.transform("sum")

    # İncelenen kaydı referanstan çıkar
    df["expected_consumption"] = (
        total - df["consumption_mwh"]
    ) / (count - 1)

    sum_squares = groups.transform(
        lambda x: (x ** 2).sum()
    )

    other_variance = (
        sum_squares
        - df["consumption_mwh"] ** 2
        - (count - 1) * df["expected_consumption"] ** 2
    ) / (count - 2)

    other_std = np.sqrt(
        other_variance.clip(lower=0)
    )

    df["z_score"] = (
        df["consumption_mwh"]
        - df["expected_consumption"]
    ) / other_std.replace(0, np.nan)

    df["anomaly"] = df["z_score"].abs() >= threshold

    return df