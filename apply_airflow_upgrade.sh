#!/usr/bin/env bash
set -euo pipefail

python3 - <<'PY'
from pathlib import Path

compose = Path("docker-compose.yaml")
if not compose.exists():
    raise SystemExit("docker-compose.yaml tidak ditemukan. Jalankan dari root repository.")
text = compose.read_text(encoding="utf-8")
mount = "    - ./scripts:/opt/airflow/scripts:ro"
new_mount = "    - ./src:/opt/airflow/src:ro"
if new_mount not in text:
    if mount not in text:
        raise SystemExit(
            "Mount scripts tidak ditemukan di docker-compose.yaml. "
            "Tambahkan manual: - ./src:/opt/airflow/src:ro pada volumes x-airflow-common."
        )
    text = text.replace(mount, mount + "\n" + new_mount, 1)
    compose.write_text(text, encoding="utf-8")

requirements = Path("requirements.txt")
existing = requirements.read_text(encoding="utf-8") if requirements.exists() else ""
if not any(line.strip().lower().startswith("pyarrow") for line in existing.splitlines()):
    with requirements.open("a", encoding="utf-8") as file:
        if existing and not existing.endswith("\n"):
            file.write("\n")
        file.write("pyarrow>=17\n")

print("Upgrade files terpasang.")
print("- src mount ditambahkan ke docker-compose.yaml")
print("- pyarrow ditambahkan ke requirements.txt")
PY
