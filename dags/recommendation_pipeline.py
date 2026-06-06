from airflow import DAG
from datetime import datetime
from airflow.operators.bash import BashOperator


default_args = {
    "owner":"oussama",
    "start_date":datetime(2026,1,1),
}

with DAG(
    dag_id="movie_recommendation_system",
    default_args=default_args,
    schedule_interval=None,
    catchup=False,
)as dag :
    
    ingest_to_hdfs = BashOperator(
        task_id="ingest_to_hdfs",
        bash_command="bash /workspace/scripts/ingest_raw_to_hdfs.sh "
    )

    train_als_model = BashOperator(
        task_id="train_als_model",
        bash_command=""" 
            docker exec recommendation-system-spark-hdfs-spark-master-1 \
            spark-submit  \
            --master spark://spark-master:7077 \
            --packages org.postgresql:postgresql:42.7.3 \
            /workspace/etl/spark.py 
        """
    )
    

    ingest_to_hdfs >> train_als_model