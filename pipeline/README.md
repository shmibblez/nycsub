# what
 
 set of scripts that download archive data, and process into staging database

 staging database is duckdb instance that stores data that is processed and then uploaded to user-facing neon postgresql db

 # scripts

- [src/lastmonthsdata.py](./src/getlastmonthsarchivedata.py)
  - gets last full month of data csvs
  - does not download duplicates
- 