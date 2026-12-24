import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd


def plot_consumption_anomalies(df, output_path):

    # Veriyi hazırla
    df = df.copy()

    df["date"] = pd.to_datetime(
        df["date"], utc=True
    ).dt.tz_convert("Europe/Istanbul")

    df = df.sort_values("date")

    anomalies = df[df["anomaly"] == True]

    # Grafik oluştur
    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(
        df["date"],
        df["consumption_mwh"],
        color="steelblue",
        linewidth=1.5,
        label="Electricity Consumption"
    )

    ax.scatter(
        anomalies["date"],
        anomalies["consumption_mwh"],
        color="red",
        s=90,
        label="Anomaly",
        zorder=5
    )

    ax.set_title(
        "Electricity Consumption Anomaly Detection - EPİAŞ"
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Consumption (MWh)")

    ax.xaxis.set_major_formatter(
        mdates.DateFormatter(
            "%d %b",
            tz=df["date"].dt.tz
        )
    )

    ax.legend()
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    # Grafiği kaydet
    fig.savefig(
        output_path,
        dpi=300
    )

    plt.close(fig)

    print("Grafik kaydedildi:", output_path)