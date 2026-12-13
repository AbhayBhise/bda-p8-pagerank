#!/usr/bin/env bash
set -euo pipefail

# Scale Test Runner (Member 3)
# Compares DegreeCount + PageRank (10 iterations) on 10K sample vs full web-Google dataset,
# recording execution time and Hadoop counters to output/summary/scale_benchmark.json.

JAR="/workspace/mapreduce/target/pagerank-mr-1.0.0.jar"
OUT_JSON="/workspace/output/summary/scale_benchmark.json"
LOG_DIR="/workspace/benchmarks/logs"
mkdir -p /workspace/output/summary "$LOG_DIR"

extract_counter() {
  local log_file="$1"
  local counter_name="$2"
  local val
  val=$(grep -E "${counter_name}=" "$log_file" | tail -n 1 | sed -E 's/.*=([0-9]+).*/\1/' || true)
  echo "${val:-0}"
}

run_timed() {
  local label="$1"
  local input_hdfs="$2"
  local deg_out="$3"
  local pr_out="$4"
  local deg_log="${LOG_DIR}/${label}_degrees.log"
  local pr_log="${LOG_DIR}/${label}_pagerank.log"

  hdfs dfs -rm -r -f "$deg_out" "$pr_out" >/dev/null 2>&1 || true

  local t0 t1 t2
  t0=$(date +%s)
  hadoop jar "$JAR" degrees "$input_hdfs" "$deg_out" 2>&1 | tee "$deg_log" >&2
  t1=$(date +%s)
  hadoop jar "$JAR" pagerank "$input_hdfs" "$pr_out" 10 2>&1 | tee "$pr_log" >&2
  t2=$(date +%s)

  local edges_total nodes_total dangling_nodes map_in reduce_out
  edges_total=$(extract_counter "$deg_log" "EDGES_TOTAL")
  nodes_total=$(extract_counter "$deg_log" "NODES_TOTAL")
  dangling_nodes=$(extract_counter "$deg_log" "DANGLING_NODES")
  map_in=$(extract_counter "$deg_log" "Map input records")
  reduce_out=$(extract_counter "$deg_log" "Reduce output records")

  echo "$((t1 - t0)) $((t2 - t1)) ${edges_total} ${nodes_total} ${dangling_nodes} ${map_in} ${reduce_out}"
}

echo "=== Running 10K Sample Benchmark ==="
read -r sample_deg_s sample_pr_s s_edges s_nodes s_dangling s_map s_red <<< \
  "$(run_timed sample /bda/p8/raw/sample/web-Google-10k.txt /bda/p8/output/degrees_sample /bda/p8/output/pagerank_sample)"

echo "=== Running Full Dataset Benchmark ==="
read -r full_deg_s full_pr_s f_edges f_nodes f_dangling f_map f_red <<< \
  "$(run_timed full /bda/p8/raw/full/web-Google.txt /bda/p8/output/degrees_full /bda/p8/output/pagerank_full)"

cat <<EOF > "$OUT_JSON"
{
  "sample_10k": {
    "degree_job_sec": ${sample_deg_s},
    "pagerank_10iter_sec": ${sample_pr_s},
    "total_sec": $((sample_deg_s + sample_pr_s)),
    "counters": {
      "edges_total": ${s_edges},
      "nodes_total": ${s_nodes},
      "dangling_nodes": ${s_dangling},
      "map_input_records": ${s_map},
      "reduce_output_records": ${s_red}
    }
  },
  "full_web_google": {
    "degree_job_sec": ${full_deg_s},
    "pagerank_10iter_sec": ${full_pr_s},
    "total_sec": $((full_deg_s + full_pr_s)),
    "counters": {
      "edges_total": ${f_edges},
      "nodes_total": ${f_nodes},
      "dangling_nodes": ${f_dangling},
      "map_input_records": ${f_map},
      "reduce_output_records": ${f_red}
    }
  }
}
EOF

echo "[benchmark] Saved scale benchmark with Hadoop counters -> $OUT_JSON"
