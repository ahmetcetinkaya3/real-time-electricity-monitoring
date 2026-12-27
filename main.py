import json
from pathlib import Path
from src.processing.data_quality import check_data_quality
from src.api.epias_client import EpiasClient
from src.processing.data_pipeline import merge_energy_data
import pandas as pd
from src.analytics.anomaly_detection import detect_anomalies
from src.visualization.charts import plot_consumption_anomalies
from src.processing.database import save_energy_data, save_ptf_data, save_anomalies
from datetime import datetime, timedelta, timezone
from src.streaming.kafka_producer import EnergyKafkaProducer

def main():

    # EPİAŞ bağlantısı
    client = EpiasClient()
    client.login()

    # Tarih aralığı
    tr_timezone = timezone(timedelta(hours=3))

    end_time = datetime.now(tr_timezone)
    start_time = end_time - timedelta(days=3)

    start_date = start_time.isoformat(timespec="seconds")
    end_date = end_time.isoformat(timespec="seconds")

    # API verilerini çek
    consumption = client.get_consumption(
        start_date,
        end_date
    )

    generation = client.get_generation(
        start_date,
        end_date
    )

    # Piyasa Takas Fiyatı verilerini çek
    ptf = client.get_ptf(start_date, end_date)

    print("PTF kayıt sayısı:", len(ptf))

    # PTF verilerini PostgreSQL'e kaydet
    save_ptf_data(ptf)

    # EPİAŞ verilerini Kafka'ya gönder
    kafka = EnergyKafkaProducer()

    kafka.send_data(
        "energy.raw.consumption",
        consumption
    )

    kafka.send_data(
        "energy.raw.generation",
        generation
    )

    kafka.send_data(
        "energy.raw.price",
        ptf
    )

    print("\n--- VERİ TOPLAMA ---")
    print("Tüketim kayıtları:", len(consumption))
    print("Üretim kayıtları:", len(generation))

    # Verileri birleştir
    merged = merge_energy_data(
        consumption,
        generation
    )

    # Verileri PostgreSQL'e kaydet
    save_energy_data(merged)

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
    
    # Son 30 günlük veriyi PostgreSQL'den oku
    from src.processing.database import get_connection

    with get_connection() as conn:
        historical_data = pd.read_sql_query(
            """
            SELECT
                event_time AS date,
                consumption_mwh
            FROM energy_measurements
            WHERE event_time >= NOW() - INTERVAL '30 days'
              AND consumption_mwh IS NOT NULL
            ORDER BY event_time
            """,
            conn
        )

    v1 = detect_anomalies(
        historical_data,
        model="v1"
    )

    v2 = detect_anomalies(
        historical_data,
        model="v2"
    )
    
    # Anomali sonuçlarını PostgreSQL'e kaydet
    save_anomalies(v2)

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
    