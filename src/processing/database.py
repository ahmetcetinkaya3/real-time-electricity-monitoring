import os
import psycopg
from getpass import getpass


def get_connection():
    password = os.getenv("POSTGRES_PASSWORD")

    if not password:
        password = getpass("PostgreSQL şifresi: ")

    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="epias_db",
        user="epias_user",
        password=password,
        connect_timeout=10
    )


if __name__ == "__main__":
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT version();")
                result = cursor.fetchone()

                print("PostgreSQL bağlantısı başarılı!")
                print("Veritabanı:", conn.info.dbname)
                print("PostgreSQL:", result[0].split(",")[0])

    except psycopg.Error as error:
        print("Veritabanı bağlantı hatası:", error)

def save_energy_data(df):
    query = """
        INSERT INTO energy_measurements (
            event_time,
            consumption_mwh,
            generation_mwh,
            difference_mwh,
            wind_mwh,
            solar_mwh,
            natural_gas_mwh
        )
        VALUES (
            %(event_time)s,
            %(consumption_mwh)s,
            %(generation_mwh)s,
            %(difference_mwh)s,
            %(wind_mwh)s,
            %(solar_mwh)s,
            %(natural_gas_mwh)s
        )
        ON CONFLICT (event_time)
        DO UPDATE SET
            consumption_mwh = EXCLUDED.consumption_mwh,
            generation_mwh = EXCLUDED.generation_mwh,
            difference_mwh = EXCLUDED.difference_mwh,
            wind_mwh = EXCLUDED.wind_mwh,
            solar_mwh = EXCLUDED.solar_mwh,
            natural_gas_mwh = EXCLUDED.natural_gas_mwh;
    """

    records = []

    for _, row in df.iterrows():
        records.append({
            "event_time": row["date"].to_pydatetime(),
            "consumption_mwh": float(row["consumption"]),
            "generation_mwh": float(row["total"]),
            "difference_mwh": float(row["difference_mwh"]),
            "wind_mwh": float(row["wind"]),
            "solar_mwh": float(row["sun"]),
            "natural_gas_mwh": float(row["naturalGas"])
        })

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, records)

    print(f"{len(records)} kayıt PostgreSQL'e aktarıldı.")

def save_ptf_data(items):
    query = """
        INSERT INTO electricity_prices (
            event_time,
            price_try,
            price_eur,
            price_usd
        )
        VALUES (
            %(event_time)s,
            %(price_try)s,
            %(price_eur)s,
            %(price_usd)s
        )
        ON CONFLICT (event_time)
        DO UPDATE SET
            price_try = EXCLUDED.price_try,
            price_eur = EXCLUDED.price_eur,
            price_usd = EXCLUDED.price_usd;
    """

    records = []

    for item in items:
        records.append({
            "event_time": item["date"],
            "price_try": item.get("price"),
            "price_eur": item.get("priceEur"),
            "price_usd": item.get("priceUsd")
        })

    if not records:
        print("Kaydedilecek PTF verisi bulunamadı.")
        return

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, records)

    print(f"{len(records)} PTF kaydı PostgreSQL'e aktarıldı.")

def save_anomalies(df):
    query = """
        INSERT INTO consumption_anomalies (
            event_time,
            consumption_mwh,
            expected_consumption_mwh,
            z_score,
            is_anomaly,
            model_version
        )
        VALUES (
            %(event_time)s,
            %(consumption_mwh)s,
            %(expected_consumption_mwh)s,
            %(z_score)s,
            %(is_anomaly)s,
            %(model_version)s
        )
        ON CONFLICT (event_time)
        DO UPDATE SET
            consumption_mwh = EXCLUDED.consumption_mwh,
            expected_consumption_mwh = EXCLUDED.expected_consumption_mwh,
            z_score = EXCLUDED.z_score,
            is_anomaly = EXCLUDED.is_anomaly,
            model_version = EXCLUDED.model_version;
    """

    records = []

    for _, row in df.iterrows():
        records.append({
            "event_time": row["date"].to_pydatetime(),
            "consumption_mwh": float(row["consumption_mwh"]),
            "expected_consumption_mwh": float(
                row["expected_consumption"]
            ),
            "z_score": float(row["z_score"]),
            "is_anomaly": bool(row["anomaly"]),
            "model_version": "v2"
        })

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, records)

    print(f"{len(records)} anomali analiz kaydı PostgreSQL'e aktarıldı.")