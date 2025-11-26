
import pyspark
from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import col, max, year, row_number
from pyspark.sql.types import StructType, StructField, StringType, DateType, DoubleType, IntegerType
import datetime

# Justification: The DataFrame approach is superior to the RDD approach for this task
# because it leverages the Catalyst optimizer for performance gains and provides a more
# readable, SQL-like API for complex data manipulations.

def calculate_yearly_stock_stats(spark):
    """
    Calculates yearly stock statistics using the Spark DataFrame API.
    """
    # 1. Define the schema for the input data
    schema = StructType([
        StructField("Symbol", StringType(), True),
        StructField("Date", DateType(), True),
        StructField("Adj Close", DoubleType(), True),
        StructField("Volume", IntegerType(), True)
    ])

    # 2. Create a simulated DataFrame
    data = [
        ("AAPL", datetime.date(2022, 1, 3), 182.01, 104487900),
        ("AAPL", datetime.date(2022, 12, 30), 129.61, 77034200),
        ("AAPL", datetime.date(2023, 1, 3), 125.07, 71223600),
        ("AAPL", datetime.date(2023, 12, 29), 192.53, 42628800),
        ("GOOG", datetime.date(2022, 1, 3), 145.07, 25215000),
        ("GOOG", datetime.date(2022, 12, 30), 88.23, 23986300),
        ("GOOG", datetime.date(2023, 1, 3), 89.12, 28134200),
        ("GOOG", datetime.date(2023, 12, 29), 140.93, 22449700)
    ]

    df = spark.createDataFrame(data, schema)

    # Add a 'Year' column
    df_with_year = df.withColumn("Year", year(col("Date")))

    # 3. Calculate the max volume for each stock and year
    df_max_volume = df_with_year.groupBy("Symbol", "Year") \
                                .agg(max("Volume").alias("Max_Volume"))

    # 4. Use a window function to find the year-end adjusted close
    window_spec = Window.partitionBy("Symbol", "Year").orderBy(col("Date").desc())

    df_with_row_num = df_with_year.withColumn("row_num", row_number().over(window_spec))

    df_year_end_close = df_with_row_num.filter(col("row_num") == 1) \
                                     .select(
                                         col("Symbol"),
                                         col("Year"),
                                         col("Adj Close").alias("Year_End_Adj_Close")
                                     )

    # 5. Join the two dataframes to get the final result
    df_final_stats = df_max_volume.join(df_year_end_close, on=["Symbol", "Year"])

    # Select the final columns in the desired order
    df_final_stats = df_final_stats.select("Symbol", "Year", "Max_Volume", "Year_End_Adj_Close")

    return df_final_stats

if __name__ == "__main__":
    # Initialize SparkSession
    spark = SparkSession.builder \
        .appName("YearlyStockStats") \
        .getOrCreate()

    # Calculate the statistics
    df_final_stats = calculate_yearly_stock_stats(spark)

    # Show the final result
    print("Final Yearly Stock Statistics:")
    df_final_stats.show()

    # Stop the SparkSession
    spark.stop()
