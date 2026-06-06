from pyspark.sql.types import StructType, StructField, IntegerType, LongType, StringType
from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator
from pyspark.sql.functions import explode, col

spark = SparkSession.builder.appName("ETL_recommendation").getOrCreate()

# Schema Definition

movies_schema = StructType([
        StructField("MovieID",IntegerType(),True),
        StructField("Title",StringType(),True),
        StructField("Genres",StringType(),True),
    ])

ratings_schema = StructType([
        StructField("UserID",IntegerType(),True),
        StructField("MovieID",IntegerType(),True),
        StructField("Rating",IntegerType(),True),
        StructField("Timestamp",LongType(),True),
    ])

users_schema = StructType([
        StructField("UserID",IntegerType(),True),
        StructField("Gender",StringType(),True),
        StructField("Age",IntegerType(),True),
        StructField("Occupation",IntegerType(),True),
        StructField("Zip-code",IntegerType(),True)
    ])


# reading the data from hdfs

df_movies = spark.read \
    .option("header",True) \
    .schema(movies_schema) \
    .option("delimiter","::") \
    .csv("hdfs://namenode:9000/data/raw/movies.dat")

df_ratings = spark.read \
    .option("header",True) \
    .schema(ratings_schema) \
    .option("delimiter","::") \
    .csv("hdfs://namenode:9000/data/raw/ratings.dat")

df_users = spark.read \
    .option("header",True) \
    .schema(users_schema) \
    .option("delimiter","::") \
    .csv("hdfs://namenode:9000/data/raw/users.dat")


# removing duplicates

df_movies = df_movies.dropDuplicates()
df_ratings = df_ratings.dropDuplicates()
df_users = df_users.dropDuplicates()

# data validation

df_ratings = df_ratings.filter("Rating >= 0 AND Rating <= 5")

# timestamp column will no be needed as a feature for the training 
df_ratings = df_ratings.select("UserID","MovieID","Rating")

# Split into 80% training and 20% testing
train_df, test_df = df_ratings.randomSplit([0.8, 0.2], seed=42)


# model definition

model_als = ALS(
    userCol = "UserID",
    itemCol = "MovieID",
    ratingCol = "Rating",
    coldStartStrategy = "drop", # removes NaN predictions
    nonnegative = True
)

trained_als_model = model_als.fit(train_df)

predictions = trained_als_model.transform(test_df)


evaluator = RegressionEvaluator(
    metricName = "rmse",
    labelCol = "Rating",
    predictionCol="prediction"
)

rmse = evaluator.evaluate(predictions)

user_recs = trained_als_model.recommendForAllUsers(10)
# user_recs.show(5, truncate=False)


flat_recs = user_recs.select(
    col("UserID"),
    explode("recommendations").alias("rec")
).select(
    col("UserID"),
    col("rec.MovieID").alias("MovieID"),
    col("rec.rating").alias("PredictedRating")
)

flat_recs_with_movies = flat_recs.join(df_movies, on="MovieID", how="left")

flat_recs_with_movies = flat_recs.join(df_movies, on="MovieID", how="left")
flat_recs_with_movies.show(5)

flat_recs_with_movies.write.mode("overwrite").parquet("/workspace/output/recommendations")


flat_recs_with_movies.write \
    .mode("overwrite") \
    .format("jdbc") \
    .option("url","jdbc:postgresql://postgres:5432/recommendation") \
    .option("dbtable","user_recommendations") \
    .option("user", "postgres") \
    .option("password", "pwd123") \
    .option("driver", "org.postgresql.Driver") \
    .save()
