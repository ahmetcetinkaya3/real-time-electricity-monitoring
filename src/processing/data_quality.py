import pandas as pd


def check_data_quality(df):

    print("\n--- VERİ KALİTESİ ---")

    # Toplam kayıt
    print("Toplam kayıt:", len(df))

    # Eksik değerler
    missing = df.isnull().sum()

    print("\nEksik değerler:")
    print(missing[missing > 0])

    # Tekrarlanan tarihler
    duplicates = df["date"].duplicated().sum()

    print("\nTekrarlanan saat:", duplicates)

    # Negatif üretim ve tüketim
    negative_generation = (
        df["total"] < 0
    ).sum()

    negative_consumption = (
        df["consumption"] < 0
    ).sum()

    print("Negatif üretim:", negative_generation)
    print("Negatif tüketim:", negative_consumption)

    # Tarih sıralaması
    df = df.sort_values("date")

    # Saatlik fark
    time_diff = df["date"].diff()

    missing_hours = (
        time_diff > pd.Timedelta(hours=1)
    ).sum()

    print("Saatlik boşluk sayısı:", missing_hours)

    return {
        "total_records": len(df),
        "duplicates": int(duplicates),
        "negative_generation": int(negative_generation),
        "negative_consumption": int(negative_consumption),
        "missing_hour_gaps": int(missing_hours)
    }