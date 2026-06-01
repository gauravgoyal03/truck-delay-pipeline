-- ============================================================
-- truck-delay-postgres.sql
-- Exploratory SQL queries run in pgAdmin4 against AWS RDS
-- Database: DB  (PostgreSQL)
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- SECTION 1 · Routes analysis
-- ────────────────────────────────────────────────────────────

-- Preview
SELECT * FROM routes_details LIMIT 10;

-- Dataset size
SELECT COUNT(*) AS total_rows FROM routes_details;

-- Unique entities
SELECT
    COUNT(DISTINCT route_id)       AS total_routes,
    COUNT(DISTINCT origin_id)      AS total_origins,
    COUNT(DISTINCT destination_id) AS total_destinations
FROM routes_details;

-- Distance extremes
SELECT
    MIN(distance) AS shortest_route_miles,
    MAX(distance) AS longest_route_miles
FROM routes_details;

-- Travel-time extremes
SELECT
    MIN(average_hours) AS fastest_route_hrs,
    MAX(average_hours) AS slowest_route_hrs
FROM routes_details;


-- ────────────────────────────────────────────────────────────
-- SECTION 2 · Routes weather analysis
-- ────────────────────────────────────────────────────────────

-- Preview
SELECT * FROM routes_weather LIMIT 10;

-- Dataset size
SELECT COUNT(*) AS total_rows FROM routes_weather;

-- Distinct routes with weather data
SELECT COUNT(DISTINCT route_id) AS distinct_routes_with_weather
FROM routes_weather;

-- Column inventory (ANSI-compatible)
SELECT column_name
FROM information_schema.columns
WHERE table_name = 'routes_weather'
ORDER BY ordinal_position;

-- Distinct thunder-chance categories
SELECT COUNT(DISTINCT chanceofthunder) AS distinct_thunder_levels
FROM routes_weather;

-- Temperature-pressure correlation (useful for feature selection)
SELECT ROUND(CORR(temp, pressure)::NUMERIC, 4) AS cor_temp_pressure
FROM routes_weather;

-- Date coverage
SELECT
    MIN(date) AS earliest_record,
    MAX(date) AS latest_record
FROM routes_weather;
