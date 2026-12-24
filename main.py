import json
from pathlib import Path
from src.processing.data_quality import check_data_quality
from src.api.epias_client import EpiasClient
from src.processing.data_pipeline import merge_energy_data
import pandas as pd
from src.analytics.anomaly_detection import detect_anomalies
from src.visualization.charts import plot_consumption_anomalies


def main():

    # EPİAŞ bağlantısı
    client = EpiasClient()
    client.login()

    # Test tarih aralığı
    start_date = "2026-12-17T00:00:00+03:00"
    end_date = "2026-12-17T23:59:59+03:00"

    # API verilerini çek
    consumption = client.get_consumption(
        start_date,
        end_date
    )

    generation = client.get_generation(
        start_date,
        end_date
    )

    print("\n--- VERİ TOPLAMA ---")
    print("Tüketim kayıtları:", len(consumption))
    print("Üretim kayıtları:", len(generation))

    # Verileri birleştir
    merged = merge_energy_data(
        consumption,
        generation
    )

    # Veri kalitesi kontrolü
    quality_report = check_data_quality(merged)

    print("\n--- VERİ İŞLEME ---")
    print("Birleştirilen kayıt:", len(merged))

    # Klasörleri oluştur
    raw_dir = Path("data/raw")
    processed_dir = Path("data/processed")

    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    # Ham tüketim verisi
    with open(
        raw_dir / "consumption.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            consumption,
            file,
            ensure_ascii=False,
            indent=2
        )

    # Ham üretim verisi
    with open(
        raw_dir / "generation.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            generation,
            file,
            ensure_ascii=False,
            indent=2
        )

    # İşlenmiş veri
    merged.to_csv(
        processed_dir / "merged_energy.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nVeriler başarıyla kaydedildi.")
    
    # 30 günlük geçmiş veriyle anomali analizi
    historical_data = pd.read_csv("merged_30days.csv")

    v1 = detect_anomalies(
        historical_data,
        model="v1"
    )

    v2 = detect_anomalies(
        historical_data,
        model="v2"
    )

    print("\n--- ANOMALİ ANALİZİ ---")
    print("İncelenen kayıt:", len(historical_data))
    print("V1 anomali:", int(v1["anomaly"].sum()))
    print("V2 anomali:", int(v2["anomaly"].sum()))

    # Sonuçları kaydet
    v2.to_csv(
        "data/processed/consumption_anomalies_v2.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("Anomali sonuçları kaydedildi.")
        # Anomali grafiğini oluştur
    plot_consumption_anomalies(
        v2,
        "data/processed/consumption_anomalies.png"
    )


if __name__ == "__main__":
    main()
    