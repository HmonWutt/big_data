from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("CountRows").getOrCreate()

trips = spark.read.parquet("hdfs://namenode:9000/data/nyc_taxi/yellow_tripdata_2024-01.parquet")
zones = spark.read.csv("hdfs://namenode:9000/data/nyc_taxi/taxi_zone_lookup.csv", header=True, inferSchema=True)

print(f"RESULT trips_rows={trips.count()}")
print(f"RESULT zones_rows={zones.count()}")

spark.stop()
