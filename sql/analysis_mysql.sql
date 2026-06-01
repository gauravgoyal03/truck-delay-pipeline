-- ============================================================
-- truck-delay-mysql.sql
-- Exploratory SQL queries run in MySQL Workbench against AWS RDS
-- Database: truckDB
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- SECTION 1 · Quick table previews
-- ────────────────────────────────────────────────────────────

SELECT * FROM truckDB.city_weather          LIMIT 10;
SELECT * FROM truckDB.drivers_details       LIMIT 10;
SELECT * FROM truckDB.truck_details         LIMIT 10;
SELECT * FROM truckDB.truck_schedule_data   LIMIT 10;
SELECT * FROM truckDB.traffic_details       LIMIT 10;


-- ────────────────────────────────────────────────────────────
-- SECTION 2 · Driver analysis
-- ────────────────────────────────────────────────────────────

-- Age summary statistics
SELECT
    COUNT(*)       AS total_drivers,
    ROUND(AVG(age), 1) AS avg_age,
    MIN(age)       AS min_age,
    MAX(age)       AS max_age
FROM truckDB.drivers_details;

-- Ratings summary
SELECT
    ROUND(AVG(ratings), 2) AS avg_rating,
    MIN(ratings)           AS min_rating,
    MAX(ratings)           AS max_rating
FROM truckDB.drivers_details;

-- Gender distribution
SELECT gender, COUNT(*) AS count_gender
FROM truckDB.drivers_details
GROUP BY gender;

-- Ratings distribution
SELECT ratings, COUNT(*) AS count_ratings
FROM truckDB.drivers_details
GROUP BY ratings
ORDER BY ratings;

-- Ratings vs average speed (ordered)
SELECT ratings, average_speed_mph
FROM truckDB.drivers_details
ORDER BY ratings;


-- ────────────────────────────────────────────────────────────
-- SECTION 3 · Truck analysis
-- ────────────────────────────────────────────────────────────

-- Fleet size
SELECT COUNT(*) AS total_trucks FROM truckDB.truck_details;

-- Age statistics
SELECT
    MIN(truck_age) AS min_truck_age,
    MAX(truck_age) AS max_truck_age,
    ROUND(AVG(truck_age), 1) AS avg_truck_age
FROM truckDB.truck_details;

-- Fuel type distribution
SELECT fuel_type, COUNT(*) AS count_fuel_type
FROM truckDB.truck_details
GROUP BY fuel_type;

-- Column inspection
SHOW COLUMNS FROM truckDB.truck_details;
SHOW COLUMNS FROM truckDB.drivers_details;


-- ────────────────────────────────────────────────────────────
-- SECTION 4 · Traffic analysis
-- ────────────────────────────────────────────────────────────

-- Distinct routes in traffic data
SELECT COUNT(DISTINCT route_id) AS total_routes
FROM truckDB.traffic_details;

-- Total traffic records
SELECT COUNT(*) AS total_traffic_records FROM truckDB.traffic_details;

-- Accident summary
SELECT accident, COUNT(*) AS count
FROM truckDB.traffic_details
GROUP BY accident;

-- Date range coverage
SELECT
    MIN(date) AS earliest_record,
    MAX(date) AS latest_record
FROM truckDB.traffic_details;

SHOW COLUMNS FROM truckDB.traffic_details;


-- ────────────────────────────────────────────────────────────
-- SECTION 5 · City weather analysis
-- ────────────────────────────────────────────────────────────

-- Row and city counts
SELECT COUNT(*)              AS total_rows,
       COUNT(DISTINCT city_id) AS total_cities
FROM truckDB.city_weather;

-- Date range
SELECT
    MIN(date) AS earliest_record,
    MAX(date) AS latest_record
FROM truckDB.city_weather;


-- ────────────────────────────────────────────────────────────
-- SECTION 6 · Truck schedule / target variable
-- ────────────────────────────────────────────────────────────

-- Total trips and fleet size in schedule
SELECT
    COUNT(*)                AS total_trips,
    COUNT(DISTINCT truck_id) AS distinct_trucks
FROM truckDB.truck_schedule_data;

-- Delay rate (key business metric)
SELECT
    delay,
    COUNT(*) AS trips,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
FROM truckDB.truck_schedule_data
GROUP BY delay;

-- Departure date range
SELECT
    MIN(departure_date) AS earliest_departure,
    MAX(departure_date) AS latest_departure
FROM truckDB.truck_schedule_data;
