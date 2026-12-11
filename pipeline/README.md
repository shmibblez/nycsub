# what
 
 set of scripts that download archive data, and process into staging database

 staging database is duckdb instance that stores data that is processed and then uploaded to user-facing neon postgresql db

 duckdb will store per-stop per-line data, all metrics are derived from this

 there will be hourly metrics for continuous analysis:
 - headway
 - dwell time
 - avg speed between stops (future)

and outlier per-stop per-hour metrics for event-based analysis
- longest headway
- longest dwell time
- slowest speed (congestion, future)

 # scripts

- [src/lastmonthsdata.py](./src/getlastmonthsarchivedata.py)
  - gets last full month of data csvs
  - does not download duplicates

# data processing
## sql
### phase 1
- for each day, load stop_times.csv into one table, trips.csv into another
- combine them into one table using `trip_uid`
  - remove duplicates
  - one row per stop per line
- move generated records into staging.train_stops
- 