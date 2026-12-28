# NYC Taxi Analysis with HDFS and Spark

Stores Uber and Lyft trip records from New York City in HDFS and analyses them
with Apache Spark. The whole cluster runs in Docker containers: one namenode,
four datanodes, one Spark master and two Spark workers.

## Requirements

- Docker with Docker Compose
- `wget`
- About 45 GB of free disk space (11 GB of downloads, plus 33 GB in HDFS,
  which keeps three copies of the data)

Run all commands from the project root.

## 1. Download the trip data

Downloads the Uber and Lyft trips for 2024-2025 (11 GB) into `data/`. If it is
interrupted, run it again to carry on where it stopped.

```bash
./download.sh 2024 2025
```

## 2. Download the zones file

Matches the zone numbers in the trip data to names such as "JFK Airport".

```bash
wget -P data https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv
```

## 3. Start the cluster

```bash
docker compose up -d
```

`init-volumes` shows as `Exited (0)` in `docker compose ps -a`. This is
expected: it only prepares the volumes, then stops.

## 4. Check the datanodes

Wait about 30 seconds, then run:

```bash
docker exec namenode hdfs dfsadmin -report | grep -E "Live|Hostname"
```

Continue once you see `Live datanodes (4)`.

## 5. Load the data into HDFS

Create the folder in HDFS, then load the zones file and all the trip files.
This takes a few minutes.

```bash
docker exec namenode hdfs dfs -mkdir -p /data/nyc_taxi/fhvhv
docker exec namenode hdfs dfs -put /local_data/taxi_zone_lookup.csv /data/nyc_taxi/
docker exec namenode sh -c 'hdfs dfs -put /local_data/fhvhv_*.parquet /data/nyc_taxi/fhvhv/'
```

Check the result. The first number is the size of the data, and the second
includes all three copies.

```bash
docker exec namenode hdfs dfs -du -s -h /data/nyc_taxi
```

## 6. Create the output folders

Spark runs as the user `spark`, so it needs its own folders to write to. The raw
data still belongs to `hadoop`, which stops the jobs from changing it by accident.

```bash
docker exec namenode hdfs dfs -mkdir -p /data/nyc_taxi/processed /data/nyc_taxi/results
docker exec namenode hdfs dfs -chown spark /data/nyc_taxi/processed /data/nyc_taxi/results
```

| HDFS folder | Contents |
|---|---|
| `/data/nyc_taxi/fhvhv` | Raw trip files |
| `/data/nyc_taxi/processed` | Cleaned data |
| `/data/nyc_taxi/results` | Results of the analysis |

## 7. Run a test job

`count_rows.py` counts the trips and zones, to check that Spark can read from HDFS.

```bash
docker exec spark-master /opt/spark/bin/spark-submit \
  --master spark://spark-master:7077 \
  /opt/jobs/count_rows.py 2>/dev/null
```

Expected output for 2024-2025:

```
RESULT trips_rows=483060132
RESULT zones_rows=265
```

`2>/dev/null` hides Spark's log. If nothing is printed, run the command without
it to see the error.

## Web interfaces

- HDFS: http://localhost:9870
- Spark: http://localhost:8080

## Work in progress

- Quality checks and data cleaning
- Trips per pickup hour
- Charts

## Stop the cluster

```bash
docker compose down
```

This keeps the data in HDFS. To delete it as well, use `docker compose down -v`.
