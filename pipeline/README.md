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
> tldr: read csv files into temp tables and join
- for each day, load stop_times.csv into one table, trips.csv into another
- combine them into one table using `trip_uid`
  - remove duplicates
  - one row per stop per line
- move generated records into daily_train_stops
  - use arrival time as base time
  - use arriving train for dwell_time and headway
### phase 2
> tldr: add metrics to prev table
- take daily_train_stops and add metrics:
  - headway 
    - LAG on arrival time
    - partition by route_id, direction_id, stop_id
    - order by arrival_time
  - dwell_time
    - cannot determine reliably from last_observed or marked_past stop fields (1s lowest and 3000+s highest on data for 28 Nov 2026)