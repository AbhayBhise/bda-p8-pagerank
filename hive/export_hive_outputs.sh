#!/usr/bin/env bash
set -euo pipefail

# Hive Runner & Summary Exporter (Member 3)
# Executes hive/p8_analytics.hql via Beeline, captures evidence, and exports
# CSV/JSON summaries matching docs/INTERFACE_CONTRACTS.md.

JDBC_URL="${HIVE_JDBC_URL:-jdbc:hive2://hive-server:10000}"
HQL_FILE="/workspace/hive/p8_analytics.hql"
SUMMARY_DIR="/workspace/output/summary"
EVIDENCE_DIR="/workspace/hive/evidence"
EVIDENCE_FILE="${EVIDENCE_DIR}/hive_outputs.txt"

mkdir -p "$SUMMARY_DIR" "$EVIDENCE_DIR"

echo "=== 1. Running Hive Warehouse DDL & Analytics HQL ==="
beeline -u "$JDBC_URL" -f "$HQL_FILE" | tee "$EVIDENCE_FILE"

echo "=== 2. Capturing HDFS Storage Size Comparison (Text vs SNAPPY ORC) ==="
{
  echo ""
  echo "=== HDFS Storage Comparison: Managed Text vs ORC (SNAPPY) ==="
  hdfs dfs -du -s -h /user/hive/warehouse/bda_p8.db/edges_managed /user/hive/warehouse/bda_p8.db/edges_orc || true
} | tee -a "$EVIDENCE_FILE"

echo "=== 3. Exporting top20_pagerank.csv ==="
beeline -u "$JDBC_URL" --outputformat=csv2 --silent=true -e "
USE bda_p8;
SET hive.auto.convert.join=false;
SET mapreduce.map.memory.mb=2048;
SET mapreduce.reduce.memory.mb=2048;
SET mapreduce.map.java.opts=-Xmx1536m;
SET mapreduce.reduce.java.opts=-Xmx1536m;
SELECT p.node_id, p.pagerank, d.in_degree, d.out_degree
FROM pagerank_scores_ext p
JOIN node_degrees_part d ON p.node_id = d.node_id
WHERE d.dataset_scope = 'full'
ORDER BY p.pagerank DESC
LIMIT 20;
" > "${SUMMARY_DIR}/top20_pagerank.csv"

echo "=== 4. Exporting top20_indegree.csv ==="
beeline -u "$JDBC_URL" --outputformat=csv2 --silent=true -e "
USE bda_p8;
SET hive.auto.convert.join=false;
SET mapreduce.map.memory.mb=2048;
SET mapreduce.reduce.memory.mb=2048;
SET mapreduce.map.java.opts=-Xmx1536m;
SET mapreduce.reduce.java.opts=-Xmx1536m;
SELECT d.node_id, d.in_degree, d.out_degree, p.pagerank
FROM node_degrees_part d
JOIN pagerank_scores_ext p ON d.node_id = p.node_id
WHERE d.dataset_scope = 'full'
ORDER BY d.in_degree DESC
LIMIT 20;
" > "${SUMMARY_DIR}/top20_indegree.csv"

echo "=== 5. Exporting degree_distribution.csv ==="
beeline -u "$JDBC_URL" --outputformat=csv2 --silent=true -e "
USE bda_p8;
SET hive.auto.convert.join=false;
WITH in_dist AS (
    SELECT in_degree AS degree, COUNT(*) AS in_count
    FROM node_degrees_part
    WHERE dataset_scope = 'full'
    GROUP BY in_degree
),
out_dist AS (
    SELECT out_degree AS degree, COUNT(*) AS out_count
    FROM node_degrees_part
    WHERE dataset_scope = 'full'
    GROUP BY out_degree
)
SELECT
    COALESCE(i.degree, o.degree) AS degree,
    COALESCE(i.in_count, 0)      AS in_count,
    COALESCE(o.out_count, 0)     AS out_count
FROM in_dist i
FULL OUTER JOIN out_dist o ON i.degree = o.degree
ORDER BY degree ASC;
" > "${SUMMARY_DIR}/degree_distribution.csv"

echo "=== 6. Exporting dangling_summary.json ==="
DANGLING_ROW=$(beeline -u "$JDBC_URL" --outputformat=csv2 --showHeader=false --silent=true -e "
USE bda_p8;
SELECT
    COUNT(*) AS total_nodes,
    SUM(CASE WHEN out_degree = 0 THEN 1 ELSE 0 END) AS dangling_nodes,
    ROUND(100.0 * SUM(CASE WHEN out_degree = 0 THEN 1 ELSE 0 END) / COUNT(*), 4) AS dangling_pct
FROM node_degrees_part
WHERE dataset_scope = 'full';
" | tr -d '\r' | tail -n 1)

IFS=',' read -r total_nodes dangling_nodes dangling_pct <<< "$DANGLING_ROW"
cat <<EOF > "${SUMMARY_DIR}/dangling_summary.json"
{
  "total_nodes": ${total_nodes},
  "dangling_nodes": ${dangling_nodes},
  "dangling_pct": ${dangling_pct}
}
EOF

echo "[hive] Exported outputs to ${SUMMARY_DIR} and ${EVIDENCE_FILE}"
