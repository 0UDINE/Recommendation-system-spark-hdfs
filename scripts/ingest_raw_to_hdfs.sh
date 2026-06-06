#!/bin/bash

# TO RUN : PS C:\Users\Oussama\Projects\Recommendation-system-spark-hdfs> bash ./scripts/ingest_raw_to_hdfs.sh

cd .devcontainer

# docker exec recommendation-system-spark-hdfs-namenode-1 hdfs dfs -rm -r /data/raw

echo "Creating HDFS directories..."
docker exec  recommendation-system-spark-hdfs-namenode-1 hdfs dfs -mkdir -p /data/raw

echo "Uploading datasets to HDFS..."
docker exec  recommendation-system-spark-hdfs-namenode-1 hdfs dfs -put -f /workspace/ml-1m/movies.dat /data/raw/
docker exec  recommendation-system-spark-hdfs-namenode-1 hdfs dfs -put -f /workspace/ml-1m/ratings.dat /data/raw/
docker exec  recommendation-system-spark-hdfs-namenode-1 hdfs dfs -put -f /workspace/ml-1m/users.dat /data/raw/

echo "Listing uploaded files..."
docker exec  recommendation-system-spark-hdfs-namenode-1 hdfs dfs -ls /data/raw

echo "Ingestion complete."