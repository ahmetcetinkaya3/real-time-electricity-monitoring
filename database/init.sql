CREATE TABLE IF NOT EXISTS energy_measurements (
    id BIGSERIAL PRIMARY KEY,
    event_time TIMESTAMPTZ NOT NULL UNIQUE,
    consumption_mwh NUMERIC(14, 2),
    generation_mwh NUMERIC(14, 2),
    difference_mwh NUMERIC(14, 2),
    wind_mwh NUMERIC(14, 2),
    solar_mwh NUMERIC(14, 2),
    natural_gas_mwh NUMERIC(14, 2),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS electricity_prices (
    id BIGSERIAL PRIMARY KEY,
    event_time TIMESTAMPTZ NOT NULL UNIQUE,
    price_try NUMERIC(14, 2),
    price_eur NUMERIC(14, 2),
    price_usd NUMERIC(14, 2),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS consumption_anomalies (
    event_time TIMESTAMPTZ PRIMARY KEY,
    consumption_mwh NUMERIC(14, 2),
    expected_consumption_mwh NUMERIC(14, 2),
    z_score NUMERIC(10, 4),
    is_anomaly BOOLEAN,
    model_version VARCHAR(10),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);