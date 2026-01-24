"""
Spark Structured Streaming: Kafka -> Feature Computation 
"""
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

# Define event schema
event_schema = StructType([
    StructField("even_id", StringType()),
    StructField("event_type", StringType()),
    StructField("user_id", StringType()),
    StructField("product_id", StringType()),
    StructField("category", StringType(), True),
    StructField("quantity", IntegerType(), True),
    StructField("price", IntegerType(), True),
    StructField("amount", DoubleType(), True),
    StructField("amount", DoubleType(), True),
    StructField("timestamp", StringType()),
    StructField("session_id", StringType())
])

def create_spark_session():
    """Create Spark session with Kafka support"""
    return SparkSession.builder \
        .appName("FeatureForge-Streaming") \
        .config("spark.jars.packages",
                "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
        .getOrCreate()


def compute_features(events_df):
    """
    Compute real-time features from event stream    
    """
    # Convert timestamp string to timestamp type
    events_df = events_df.withColumn(
        "event_timestamp",
        to_timestamp(col("timestamp"))
    )

    # Define watermark (handle late events up to 10 minutes)
    events_with_watermark = events_df.withWatermark("event_timestamp", "10 minutes")

    # Compute features with 1-hour window
    features_1h = events_with_watermark.groupBy(
        window(col("event_timestamp"), "1 hour", "5 minutes"), # 1h window, 5min slide
        col("user_id")
    ).agg(
        count(when(col("event_type") == "product_view", 1)).alias("views_last_1h"),
        count(when(col("event_type") == "add_to_cart", 1)).alias("carts_last_1h"),
        count(when(col("event_type") == "purchase", 1)).alias("purchases_last_1h"),
        countDistinct(when(col("event_type") == "product_view", col("product_id"))).alias("unique_products_1h"),
        sum(when(col("event_type") == "purchase", col("amount"))).alias("spend_last_1h")
    )

    # Add feature metadata
    features_final = features_1h.select(
        col("user_id"),
        col("window.start").alias("window_start"),
        col("window.end").alias("window_end"),
        col("views_last_1h"),
        col("carts_last_1h"),
        col("purchases_last_1h"),
        col("unique_products_1h"),
        coalesce(col("spend_last_1h"), lit(0.0)).alias("spend_last_1h"),
        current_timestamp().alias("compounded_at")
    )

    return features_final

def main():
    print("🚀 Starting Spark Streaming processor...")

    # Create Spark session
    spark = create_spark_session()
    spark.sparkContext.setLogLevel("WARN")

    print("✓ Spark session created")

    # Read from Kafka
    kafka_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", "kafka:29092") \
        .option("subscribe", "user-events") \
        .option("startingOffsets", "latest") \
        .load()
    
    print("✓ Connected to Kafka topic: user-events")

    # Parse JSON events
    events_df = kafka_df.select(
        from_json(col("value").cast("string"), event_schema).alias("event")
    ).select("event.*")

    print("✓ Parsing events...")

    # Compute features
    features_df = compute_features(events_df)

    print("✓ Computing features...")

    # Write to console (for now - we'll add Redis later)

    query = features_df.writeStream \
        .outputMode("update") \
        .format("console") \
        .option("truncate", False) \
        .trigger(processingTime="30 seconds") \
        .start()
    
    print("✅ Streaming query started!")
    print("📊 Features will be displayed every 30 seconds\n")
    print("Press Ctrl+C to stop\n")

    query.awaitTermination()


if __name__ == "__main__":
    main()