from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# 1. Entry point to Spark (connects to the cluster)
spark = SparkSession.builder.appName("NYC-Taxi-Top-Pickup-Zones").getOrCreate()

# 2. EXTRACT: Read both datasets from HDFS
trips = spark.read.parquet(
    "hdfs://namenode:9000/data/nyc_taxi/yellow_tripdata_2024-01.parquet"
)
zones = spark.read.csv(
    "hdfs://namenode:9000/data/nyc_taxi/taxi_zone_lookup.csv",
    header=True,
    inferSchema=True,
)

# 3. TRANSFORM: Join 3M trips with 265 zones, then aggregate
top_zones = (
    trips.join(F.broadcast(zones), trips.PULocationID == zones.LocationID, "left")
    .groupBy("Borough", "Zone")
    .agg(
        F.count("*").alias("total_trips"),
        F.round(F.sum("total_amount"), 2).alias("total_revenue"),
        F.round(F.avg("tip_amount"), 2).alias("avg_tip"),
    )
    .orderBy(F.desc("total_trips"))
)

# Show top 15 in the terminal
top_zones.show(15, truncate=False)

# 4. LOAD: Write the result back to HDFS as Parquet
top_zones.write.mode("overwrite").parquet(
    "hdfs://namenode:9000/output/top_pickup_zones"
)

spark.stop()
