Markdown
# Real-Time Electricity Monitoring & Anomaly Detection

An end-to-end data pipeline that fetches electricity consumption, generation, and Market Clearing Price (PTF) data from the EPİAŞ Transparency Platform API, streams raw events to Apache Kafka, stores records in PostgreSQL, performs data quality checks and anomaly detection (v1/v2), and generates visualizations.

## Project Structure

```text
.
├── main.py                        # Main pipeline entry point
├── docker-compose.yml             # Local services configuration (PostgreSQL, Kafka, etc.)
├── .gitignore                     # Git ignored files
├── README.md                      # Project documentation
├── database/
│   └── init.sql                   # Database schema initialization script
└── src/
    ├── analytics/
    │   └── anomaly_detection.py   # Anomaly detection (v1 / v2)
    ├── api/
    │   └── epias_client.py        # EPİAŞ API client
    ├── processing/
    │   ├── data_pipeline.py       # Data merging and transformation
    │   ├── data_quality.py        # Data quality checks
    │   └── database.py            # PostgreSQL read/write helpers
    ├── streaming/
    │   └── kafka_producer.py      # Kafka producer
    └── visualization/
        └── charts.py              # Plotting utilities
Prerequisites
Python 3.10+

Docker and Docker Compose

EPİAŞ Transparency Platform API credentials

Setup
Create and activate a virtual environment, then install dependencies:

Bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
(If requirements.txt is not yet in the repository, install the packages used by main.py and src/.)

Configure your environment variables in a .env file (EPİAŞ API credentials and PostgreSQL connection settings). Do not commit .env to version control.

Start the required services:

Bash
docker compose up -d
Usage
Run the main pipeline:

Bash
python main.py
The script executes the following steps:

Fetches the last 3 days of consumption, generation, and PTF data (UTC+3).

Saves PTF data to PostgreSQL and publishes raw payloads to Kafka topics (energy.raw.consumption, energy.raw.generation, energy.raw.price).

Merges consumption and generation datasets, runs quality checks, and writes them to PostgreSQL.

Queries the last 30 days of consumption data from PostgreSQL, runs v1 and v2 anomaly detection, and saves v2 results back to PostgreSQL.

Exports raw JSON files, processed CSV files, and the anomaly chart.

Outputs
Generated locally when main.py runs (not tracked in the repository tree):

data/raw/consumption.json

data/raw/generation.json

data/processed/merged_energy.csv

data/processed/consumption_anomalies_v2.csv

data/processed/consumption_anomalies.png