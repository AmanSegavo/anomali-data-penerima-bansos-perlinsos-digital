from datetime import timedelta
import sys

import pendulum

sys.path.insert(0, "/opt/airflow/src")

try:
    from airflow.sdk import dag, task
except ImportError:
    from airflow.decorators import dag, task

from perlinsos.pipeline import (
    create_missing_value_audit,
    create_quality_report,
    extract_dataset,
    integrate_datasets,
    save_csv,
    save_parquet,
    validate_dataset,
)


@dag(
    dag_id="perlinsos_bps_pipeline",
    description=(
        "ETL data kemiskinan dan akses internet tingkat provinsi dari BPS"
    ),
    start_date=pendulum.datetime(2026, 1, 1, tz="Asia/Jakarta"),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["perlinsos", "bps", "etl", "data-quality"],
)
def perlinsos_bps_pipeline():

    # =========================
    # EXTRACTION
    # =========================

    @task(task_id="extract_kemiskinan")
    def extract_kemiskinan():
        return extract_dataset("kemiskinan")

    @task(task_id="extract_internet")
    def extract_internet():
        return extract_dataset("internet")

    # =========================
    # VALIDATION
    # =========================

    @task(task_id="validate_kemiskinan")
    def validate_kemiskinan(extraction):
        return validate_dataset(extraction)

    @task(task_id="validate_internet")
    def validate_internet(extraction):
        return validate_dataset(extraction)

    # =========================
    # INTEGRATION
    # =========================

    @task(task_id="integrate_data")
    def integrate_data(poverty, internet):
        return integrate_datasets(poverty, internet)

    # =========================
    # MISSING VALUE AUDIT
    # =========================

    @task(task_id="missing_value_audit")
    def build_missing_value_audit(poverty, internet):
        return create_missing_value_audit(
            poverty,
            internet,
        )

    # =========================
    # DATA QUALITY REPORT
    # =========================

    @task(task_id="data_quality_report")
    def data_quality_report(integrated, audit):
        return create_quality_report(
            integrated,
            audit,
        )

    # =========================
    # SAVE OUTPUT
    # =========================

    @task(task_id="save_csv")
    def save_as_csv(integrated, quality):
        return save_csv(integrated, quality)

    @task(task_id="save_parquet")
    def save_as_parquet(integrated, quality):
        return save_parquet(integrated, quality)

    # =========================
    # TASK DEPENDENCIES
    # =========================

    poverty_raw = extract_kemiskinan()
    internet_raw = extract_internet()

    poverty_valid = validate_kemiskinan(poverty_raw)
    internet_valid = validate_internet(internet_raw)

    integrated = integrate_data(
        poverty_valid,
        internet_valid,
    )

    audit = build_missing_value_audit(
        poverty_valid,
        internet_valid,
    )

    quality = data_quality_report(
        integrated,
        audit,
    )

    save_as_csv(integrated, quality)
    save_as_parquet(integrated, quality)


perlinsos_bps_pipeline()