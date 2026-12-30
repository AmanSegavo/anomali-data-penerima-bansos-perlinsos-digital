"""DAG Airflow mingguan & manual untuk pemantauan sopan multi-sumber publik.

Jadwal: setiap Senin pukul 06:00 WIB (0 6 * * 1), catchup=False.
Bisa dipicu kapan saja dari UI Airflow (Trigger DAG w/ config) atau CLI.
Output masuk ke /opt/airflow/data/processed/pantau_publik/ (sudah ter-mount rw).
"""
from __future__ import annotations

import json
import sys
from datetime import timedelta
from pathlib import Path

import pendulum

sys.path.insert(0, "/opt/airflow/scripts")

from airflow.sdk import Param, dag, get_current_context, task  # noqa: E402

import pantau_sumber as ps  # noqa: E402

DEFAULT_EXTRA_CONFIG = Path(
    "/opt/airflow/data/processed/pantau_publik/sumber_tambahan.json"
)


@dag(
    dag_id="perlinsos_pantau_publik",
    description=(
        "Pemantauan sopan mingguan & manual halaman publik resmi Perlinsos, "
        "JDIH BPK, BPS, BPK, Kemenkeu, World Bank, dan Wayback Machine"
    ),
    start_date=pendulum.datetime(2026, 12, 28, tz="Asia/Jakarta"),
    schedule="0 6 * * 1",
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
    },
    params={
        "kelompok": Param(
            default=[],
            type="array",
            description=(
                "Opsional filter kelompok (portal_kemensos, regulasi_bpk, "
                "statistik_bps, audit_anggaran, kajian_independen, arsip_web). "
                "Kosong = semua."
            ),
        ),
        "delay_seconds": Param(
            default=3.0,
            type="number",
            description="Jeda sopan antar permintaan ke domain yang sama (detik).",
        ),
        "dry_run": Param(
            default=False,
            type="boolean",
            description="Jika true, hanya simulasi URL tanpa permintaan HTTP.",
        ),
        "extra_config_path": Param(
            default=str(DEFAULT_EXTRA_CONFIG),
            type="string",
            description="Path JSON daftar sumber tambahan (diabaikan jika tidak ada).",
        ),
    },
    tags=["perlinsos", "osint-publik", "monitoring", "mingguan"],
)
def perlinsos_pantau_publik():

    @task(task_id="kelompokkan_sumber")
    def kelompokkan_sumber() -> list[dict]:
        params = get_current_context().get("params") or {}
        raw_cfg = params.get("extra_config_path") or ""
        config_path = Path(raw_cfg) if raw_cfg else None
        selected = params.get("kelompok") or None
        sources = ps.load_sources(config_path=config_path, kelompok=selected)
        grouped: dict[str, list[dict[str, str]]] = {}
        for item in sources:
            grouped.setdefault(item["kelompok"], []).append(item)
        return [
            {"kelompok": key, "sources": items}
            for key, items in sorted(grouped.items())
        ]

    @task(task_id="pantau_kelompok", max_active_tis_per_dag=2)
    def pantau_kelompok(batch: dict) -> dict:
        params = get_current_context().get("params") or {}
        return ps.monitor_sources(
            sources=batch["sources"],
            out_dir=ps.DEFAULT_OUT_DIR,
            delay_seconds=float(params.get("delay_seconds", 3.0)),
            respect_robots=True,
            dry_run=bool(params.get("dry_run", False)),
        )

    @task(task_id="gabungkan_dan_laporkan")
    def gabungkan_dan_laporkan(results: list[dict]) -> dict:
        all_rows = [row for res in results for row in res["rows"]]
        all_docs = [doc for res in results for doc in res["docs"]]
        summary = ps.write_consolidated_outputs(
            all_rows, all_docs, out_dir=ps.DEFAULT_OUT_DIR
        )
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return summary

    batches = kelompokkan_sumber()
    hasil = pantau_kelompok.expand(batch=batches)
    gabungkan_dan_laporkan(hasil)  # type: ignore[arg-type]


perlinsos_pantau_publik()