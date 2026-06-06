CREATE EXTENSION IF NOT EXISTS timescaledb;

-- After the tables are created by SQLAlchemy, we need to convert market_ticks and historical_eod to TimescaleDB hypertables.
-- We'll do this safely via DO blocks so it won't crash if they aren't created yet or are already hypertables.
DO $$
BEGIN
    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'market_ticks') THEN
        IF NOT EXISTS (SELECT FROM timescaledb_information.hypertables WHERE hypertable_name = 'market_ticks') THEN
            PERFORM create_hypertable('market_ticks', 'time', chunk_time_interval => INTERVAL '1 day');
        END IF;
    END IF;

    IF EXISTS (SELECT FROM pg_tables WHERE schemaname = 'public' AND tablename = 'historical_eod') THEN
        IF NOT EXISTS (SELECT FROM timescaledb_information.hypertables WHERE hypertable_name = 'historical_eod') THEN
            PERFORM create_hypertable('historical_eod', 'date', chunk_time_interval => INTERVAL '1 month');
        END IF;
    END IF;
END $$;
