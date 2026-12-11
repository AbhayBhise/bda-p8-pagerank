#!/usr/bin/env bash
set -euo pipefail

# End-to-End Pipeline Orchestrator (Member 1 - Tech Lead)
# Run inside the `bda-client` Docker container: docker exec -it bda-client bash /workspace/scripts/run_pipeline.sh

echo "=== Step 1: Build Java MapReduce Fat JAR ==="
mvn -f /workspace/mapreduce/pom.xml clean package -DskipTests

echo "=== Step 2: Download & Prepare SNAP web-Google + 10K Sample ==="
python3 /workspace/data/download_and_prepare.py --root /workspace/data --sample-nodes 10000

echo "=== Step 3: Setup HDFS & Capture fsck/Replication/BlockSize ==="
bash /workspace/hdfs/setup_hdfs.sh

echo "=== Step 4: Run Java MapReduce (10K Sample + Full) & Benchmarks ==="
bash /workspace/benchmarks/scale_test.sh

echo "=== Step 5: Run Apache Pig Degree Analysis ==="
pig -x mapreduce \
  -param INPUT_PATH=/bda/p8/raw/full/web-Google.txt \
  -param OUT_DIR=/bda/p8/pig/full \
  /workspace/pig/degree_analysis.pig

echo "=== Step 6: Run Apache Hive Analytics ==="
beeline -u jdbc:hive2://hive-server:10000 -f /workspace/hive/p8_analytics.hql

echo "=== Step 7: Pull 10K Sample PageRank & Run NetworkX Validation ==="
mkdir -p /workspace/output/raw/pagerank_sample_final
hdfs dfs -get -f /bda/p8/output/pagerank_sample/final/part-* /workspace/output/raw/pagerank_sample_final/
python3 /workspace/validation/networkx_pagerank.py

echo "=== Step 8: Generate Matplotlib Charts ==="
python3 /workspace/viz/generate_charts.py

echo "=== Pipeline Complete ==="
