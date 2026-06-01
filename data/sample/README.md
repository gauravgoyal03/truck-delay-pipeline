# Sample Data

Place the training CSVs here to run the notebook in **local mode** (`USE_LOCAL = True`).

## Required files

| File | Description |
|---|---|
| `routes_table.csv` | Route origin, destination, distance, avg hours |
| `routes_weather.csv` | 6-hourly weather per route |
| `drivers_table.csv` | Driver demographics, ratings, style |
| `trucks_table.csv` | Truck age, capacity, fuel type |
| `traffic_table.csv` | Hourly vehicle counts and accident flags |
| `truck_schedule_table.csv` | Trips with departure, arrival, and delay label |
| `city_weather.csv` | Hourly weather per city |

These files are **not tracked by git** (see `.gitignore`).
They can be obtained from the project's AWS RDS backup or the course data package.
