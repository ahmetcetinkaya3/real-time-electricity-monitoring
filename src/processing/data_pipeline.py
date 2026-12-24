import pandas as pd


def merge_energy_data(consumption, generation):

    # API verilerini DataFrame'e dönüştür
    consumption_df = pd.DataFrame(consumption)
    generation_df = pd.DataFrame(generation)

    # Tarihleri dönüştür
    consumption_df["date"] = pd.to_datetime(
        consumption_df["date"], utc=True
    )

    generation_df["date"] = pd.to_datetime(
        generation_df["date"], utc=True
    )

    # Türkiye saatine dönüştür
    consumption_df["date"] = (
        consumption_df["date"].dt.tz_convert("Europe/Istanbul")
    )

    generation_df["date"] = (
        generation_df["date"].dt.tz_convert("Europe/Istanbul")
    )

    # Aynı saatlerdeki kayıtları birleştir
    merged = pd.merge(
        consumption_df,
        generation_df,
        on="date",
        how="inner",
        validate="one_to_one"
    )

    # Üretim-tüketim farkını hesapla
    merged["difference_mwh"] = (
        merged["total"] - merged["consumption"]
    )

    return merged