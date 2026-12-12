#!/usr/bin/env bash
set -euo pipefail

# HDFS Setup & Exam Verification Script (Member 2)
# Execute inside bda-client container:
#   docker exec -it bda-client bash /workspace/hdfs/setup_hdfs.sh
#
# Verifies:
#   - >=3 HDFS directories (/bda/p8/raw/full, /bda/p8/raw/sample, /bda/p8/raw/blocksize_test, /bda/p8/output, /bda/p8/pig, /bda/p8/hive)
#   - hdfs fsck /bda/p8/raw -files -blocks -locations -> hdfs/evidence/fsck_output.txt
#   - Replication factor change (setrep -w 2 + stat before/after) -> hdfs/evidence/replication_change.txt
#   - Non-default block size (64MB = 67108864 bytes) -> hdfs/evidence/blocksize_64m.txt

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
EVIDENCE_DIR="${SCRIPT_DIR}/evidence"
mkdir -p "${EVIDENCE_DIR}"

echo "=== 1. Creating HDFS directories ==="
hdfs dfs -mkdir -p /bda/p8/raw/full
hdfs dfs -mkdir -p /bda/p8/raw/sample
hdfs dfs -mkdir -p /bda/p8/raw/blocksize_test
hdfs dfs -mkdir -p /bda/p8/output
hdfs dfs -mkdir -p /bda/p8/pig
hdfs dfs -mkdir -p /bda/p8/hive

echo "=== 2. Uploading 10K sample & full web-Google dataset ==="
hdfs dfs -D dfs.replication=1 -put -f "${WORKSPACE_DIR}/data/sample/web-Google-10k.txt" /bda/p8/raw/sample/
hdfs dfs -put -f "${WORKSPACE_DIR}/data/processed/web-Google.txt" /bda/p8/raw/full/

echo "=== 3. Non-default block size upload (64MB = 67108864 bytes vs default 128MB) ==="
hdfs dfs -D dfs.blocksize=67108864 -put -f "${WORKSPACE_DIR}/data/processed/web-Google.txt" /bda/p8/raw/blocksize_test/web-Google-64m.txt

{
  echo "# Non-Default Block Size Verification (64MB = 67108864 bytes vs default 128MB = 134217728 bytes)"
  echo "# Command: hdfs dfs -D dfs.blocksize=67108864 -put -f /workspace/data/processed/web-Google.txt /bda/p8/raw/blocksize_test/web-Google-64m.txt"
  echo ""
  echo "--- Default 128MB Upload (/bda/p8/raw/full/web-Google.txt) ---"
  hdfs dfs -stat "%n | rep=%r | blocksize=%o | size=%b" /bda/p8/raw/full/web-Google.txt
  echo ""
  echo "--- Custom 64MB Upload (/bda/p8/raw/blocksize_test/web-Google-64m.txt) ---"
  hdfs dfs -stat "%n | rep=%r | blocksize=%o | size=%b" /bda/p8/raw/blocksize_test/web-Google-64m.txt
  echo ""
  echo "--- HDFS fsck on 64MB blocksize file (shows 2 blocks instead of 1) ---"
  hdfs fsck /bda/p8/raw/blocksize_test/web-Google-64m.txt -files -blocks -locations
} | tee "${EVIDENCE_DIR}/blocksize_64m.txt"

echo "=== 4. Replication factor change on sample file ==="
{
  echo "# Replication Factor Change Verification"
  echo "# Target file: /bda/p8/raw/sample/web-Google-10k.txt"
  echo ""
  echo "--- BEFORE setrep ---"
  hdfs dfs -stat "%n | rep=%r | blocksize=%o | size=%b" /bda/p8/raw/sample/web-Google-10k.txt
  echo ""
  echo "--- Running: hdfs dfs -setrep -w 2 /bda/p8/raw/sample/web-Google-10k.txt ---"
  timeout 120 hdfs dfs -setrep -w 2 /bda/p8/raw/sample/web-Google-10k.txt 2>&1
  echo ""
  echo "--- AFTER setrep ---"
  hdfs dfs -stat "%n | rep=%r | blocksize=%o | size=%b" /bda/p8/raw/sample/web-Google-10k.txt
} | tee "${EVIDENCE_DIR}/replication_change.txt"

echo "=== 5. HDFS fsck output (blocks & locations) ==="
{
  echo "# HDFS Directory Listing (/bda/p8)"
  hdfs dfs -ls -R /bda/p8
  echo ""
  echo "# HDFS fsck (/bda/p8/raw -files -blocks -locations)"
  hdfs fsck /bda/p8/raw -files -blocks -locations
} | tee "${EVIDENCE_DIR}/fsck_output.txt"

echo "=== HDFS Setup & Evidence Capture Complete ==="
