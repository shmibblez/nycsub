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
- 