
import pendulum

from airflow.sdk import dag, task
from src.pipeline import run_pipeline


@dag(
    dag_id="amazon_water_bottles_etl",
    description="Amazon USA Water Bottles ETL Pipeline",
    schedule=None,
    start_date=pendulum.datetime(2026, 11, 26, tz="UTC"),
    catchup=False,
    tags=["amazon", "etl", "data-engineering"],
)
def amazon_water_bottles_etl():

    @task
    def execute_etl_pipeline():

        print("Starting Amazon Water Bottles ETL Pipeline")

        result = run_pipeline(product_limit=None)

        print("\nETL PIPELINE SUMMARY")
        print("====================")

        for key, value in result.items():
            print(f"{key}: {value}")

        return result

    execute_etl_pipeline()


amazon_water_bottles_etl()
