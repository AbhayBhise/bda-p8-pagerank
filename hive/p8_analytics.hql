-- Apache Hive Analytics for BDA P8 (Member 3)
-- Includes: External table, Managed table, ORC table, Partitioned table, JOIN + GROUP BY + Aggregation

CREATE DATABASE IF NOT EXISTS bda_p8;
USE bda_p8;

SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;

-- 1. EXTERNAL TABLE: Raw edge list in HDFS
DROP TABLE IF EXISTS edges_raw_ext;
CREATE EXTERNAL TABLE edges_raw_ext (
    from_node STRING,
    to_node   STRING
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/bda/p8/raw/full'
TBLPROPERTIES ("skip.header.line.count"="0");

-- 2. MANAGED TABLE: Clean deduplicated edges
DROP TABLE IF EXISTS edges_managed;
CREATE TABLE edges_managed (
    from_node STRING,
    to_node   STRING
)
STORED AS TEXTFILE;

INSERT OVERWRITE TABLE edges_managed
SELECT DISTINCT from_node, to_node
FROM edges_raw_ext
WHERE from_node IS NOT NULL
  AND to_node IS NOT NULL
  AND from_node NOT LIKE '#%';

-- 3. ORC TABLE: Columnar compressed storage for fast analytics
DROP TABLE IF EXISTS edges_orc;
CREATE TABLE edges_orc (
    from_node STRING,
    to_node   STRING
)
STORED AS ORC
TBLPROPERTIES ("orc.compress"="SNAPPY");

INSERT OVERWRITE TABLE edges_orc
SELECT from_node, to_node FROM edges_managed;

-- 4. PARTITIONED TABLE: Node degrees partitioned by dataset_scope ('full' vs 'sample')
DROP TABLE IF EXISTS node_degrees_part;
CREATE TABLE node_degrees_part (
    node_id    STRING,
    in_degree  BIGINT,
    out_degree BIGINT
)
PARTITIONED BY (dataset_scope STRING)
STORED AS ORC;

-- Compute In-Degree and Out-Degree via FULL OUTER JOIN + GROUP BY + Aggregation
WITH out_deg AS (
    SELECT from_node AS node_id, COUNT(*) AS out_degree
    FROM edges_orc
    GROUP BY from_node
),
in_deg AS (
    SELECT to_node AS node_id, COUNT(*) AS in_degree
    FROM edges_orc
    GROUP BY to_node
)
INSERT OVERWRITE TABLE node_degrees_part PARTITION (dataset_scope='full')
SELECT
    COALESCE(i.node_id, o.node_id) AS node_id,
    COALESCE(i.in_degree, 0)       AS in_degree,
    COALESCE(o.out_degree, 0)      AS out_degree
FROM in_deg i
FULL OUTER JOIN out_deg o
  ON i.node_id = o.node_id;

-- 5. EXTERNAL TABLE for MapReduce PageRank output
DROP TABLE IF EXISTS pagerank_scores_ext;
CREATE EXTERNAL TABLE pagerank_scores_ext (
    node_id  STRING,
    pagerank DOUBLE
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/bda/p8/output/pagerank_full/final';

-- Q1: Top 20 pages by PageRank joined with In-Degree & Out-Degree
SELECT
    p.node_id,
    p.pagerank,
    d.in_degree,
    d.out_degree
FROM pagerank_scores_ext p
JOIN node_degrees_part d
  ON p.node_id = d.node_id
WHERE d.dataset_scope = 'full'
ORDER BY p.pagerank DESC
LIMIT 20;

-- Q1b: Top 20 pages by In-Degree joined with PageRank
SELECT
    d.node_id,
    d.in_degree,
    d.out_degree,
    p.pagerank
FROM node_degrees_part d
JOIN pagerank_scores_ext p
  ON d.node_id = p.node_id
WHERE d.dataset_scope = 'full'
ORDER BY d.in_degree DESC
LIMIT 20;

-- Q2: Count total nodes and pages with NO outgoing links (dangling nodes)
SELECT
    COUNT(*) AS total_nodes,
    SUM(CASE WHEN out_degree = 0 THEN 1 ELSE 0 END) AS dangling_nodes,
    ROUND(100.0 * SUM(CASE WHEN out_degree = 0 THEN 1 ELSE 0 END) / COUNT(*), 4) AS dangling_pct
FROM node_degrees_part
WHERE dataset_scope = 'full';

-- Q3: In-Degree distribution for log-log plotting
SELECT
    in_degree AS degree,
    COUNT(*)  AS node_count
FROM node_degrees_part
WHERE dataset_scope = 'full'
GROUP BY in_degree
ORDER BY degree ASC;
