#!/usr/bin/env bash
set -euo pipefail

# HDFS Setup & Exam Verification Script (Member 2)
# Demonstrates: >=3 HDFS directories, fsck output, replication change, non-default block size (64MB)

echo "=== 1. Creating HDFS directories ==="
hdfs dfs -mkdir -p /bda/p8/raw/full
hdfs dfs -mkdir -p /bda/p8/raw/sample
hdfs dfs -mkdir -p /bda/p8/raw/blocksize_test
hdfs dfs -mkdir -p /bda/p8/output
hdfs dfs -mkdir -p /bda/p8/pig
hdfs dfs -mkdir -p /bda/p8/hive

echo "=== 2. Uploading 10K sample & full web-Google dataset ==="
hdfs dfs -put -f /workspace/data/sample/web-Google-10k.txt /bda/p8/raw/sample/
hdfs dfs -put -f /workspace/data/processed/web-Google.txt /bda/p8/raw/full/

echo "=== 3. Non-default block size upload (64MB = 67108864 bytes vs default 128MB) ==="
hdfs dfs -D dfs.blocksize=67108864 -put -f /workspace/data/processed/web-Google.txt /bda/p8/raw/blocksize_test/web-Google-64m.txt

echo "=== 4. Replication factor change on sample file ==="
hdfs dfs -stat "%n | rep=%r | blocksize=%o | size=%b" /bda/p8/raw/sample/web-Google-10k.txt
hdfs dfs -setrep -w 2 /bda/p8/raw/sample/web-Google-10k.txt || echo "[warn] Single-datanode cluster caps actual replicas at 1, requested=2 recorded."
hdfs dfs -stat "%n | rep=%r | blocksize=%o | size=%b" /bda/p8/raw/sample/web-Google-10k.txt

echo "=== 5. HDFS fsck output (blocks & locations) ==="
hdfs fsck /bda/p8/raw -files -blocks -locations
