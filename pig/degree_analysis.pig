-- Apache Pig Degree & Distribution Analysis (Member 2)
-- Uses 9 Pig operators: LOAD, FILTER, DISTINCT, GROUP, FOREACH, ORDER, LIMIT, JOIN, SPLIT
-- Plus built-in functions: COUNT, LOG10

SET job.name 'BDA-P8-Pig-Degree-Analysis';

-- Ensure idempotent output directories when re-running
rmf $OUT_DIR/top20_in_degree;
rmf $OUT_DIR/top20_in_degree_full;
rmf $OUT_DIR/top20_out_degree;
rmf $OUT_DIR/dangling_count;
rmf $OUT_DIR/degree_dist;
rmf $OUT_DIR/in_degree_distribution;

-- 1. LOAD raw edge list (tab-separated)
raw_edges = LOAD '$INPUT_PATH' USING PigStorage('\t') AS (from_node:chararray, to_node:chararray);

-- 2. FILTER out any residual empty or comment lines
clean_edges = FILTER raw_edges BY (from_node IS NOT NULL) AND (to_node IS NOT NULL) AND NOT (from_node MATCHES '^#.*');

-- 3. DISTINCT edges (defensive deduplication)
unique_edges = DISTINCT clean_edges;

-- 4. GROUP + FOREACH: Out-degree per source node
grp_out = GROUP unique_edges BY from_node;
out_degrees = FOREACH grp_out GENERATE group AS node_id, COUNT(unique_edges) AS out_degree;

-- 5. GROUP + FOREACH: In-degree per target node
grp_in = GROUP unique_edges BY to_node;
in_degrees = FOREACH grp_in GENERATE group AS node_id, COUNT(unique_edges) AS in_degree;

-- 6. FULL OUTER JOIN to combine In-Degree and Out-Degree per node (includes 0-in and 0-out nodes)
joined_deg = JOIN in_degrees BY node_id FULL OUTER, out_degrees BY node_id;
node_degrees = FOREACH joined_deg GENERATE
    (in_degrees::node_id IS NOT NULL ? in_degrees::node_id : out_degrees::node_id) AS node_id,
    (in_degrees::in_degree IS NOT NULL ? in_degrees::in_degree : 0L) AS in_degree,
    (out_degrees::out_degree IS NOT NULL ? out_degrees::out_degree : 0L) AS out_degree;

-- 7. ORDER + LIMIT: Top 20 pages by In-Degree (schema: node_id \t in_degree, plus full with out_degree)
ordered_in = ORDER node_degrees BY in_degree DESC, out_degree DESC;
top20_in_full = LIMIT ordered_in 20;
top20_in = FOREACH top20_in_full GENERATE node_id, in_degree;
STORE top20_in INTO '$OUT_DIR/top20_in_degree' USING PigStorage('\t');
STORE top20_in_full INTO '$OUT_DIR/top20_in_degree_full' USING PigStorage('\t');

-- 8. ORDER + LIMIT: Top 20 pages by Out-Degree (schema: node_id \t out_degree)
ordered_out = ORDER out_degrees BY out_degree DESC;
top20_out = LIMIT ordered_out 20;
STORE top20_out INTO '$OUT_DIR/top20_out_degree' USING PigStorage('\t');

-- 9. SPLIT nodes into Dangling (out_degree == 0) vs Active (out_degree > 0)
SPLIT node_degrees INTO dangling_nodes IF out_degree == 0L, active_nodes IF out_degree > 0L;
dangling_grp = GROUP dangling_nodes ALL;
dangling_cnt = FOREACH dangling_grp GENERATE 'dangling_nodes' AS metric, COUNT(dangling_nodes) AS total;
STORE dangling_cnt INTO '$OUT_DIR/dangling_count' USING PigStorage('\t');

-- 10. Combined In-Degree & Out-Degree Distribution (schema: degree \t in_node_count \t out_node_count)
dist_in_grp = GROUP node_degrees BY in_degree;
in_deg_dist = FOREACH dist_in_grp GENERATE group AS degree, COUNT(node_degrees) AS in_count;

dist_out_grp = GROUP node_degrees BY out_degree;
out_deg_dist = FOREACH dist_out_grp GENERATE group AS degree, COUNT(node_degrees) AS out_count;

joined_dist = JOIN in_deg_dist BY degree FULL OUTER, out_deg_dist BY degree;
combined_dist = FOREACH joined_dist GENERATE
    (in_deg_dist::degree IS NOT NULL ? in_deg_dist::degree : out_deg_dist::degree) AS degree,
    (in_deg_dist::in_count IS NOT NULL ? in_deg_dist::in_count : 0L) AS in_count,
    (out_deg_dist::out_count IS NOT NULL ? out_deg_dist::out_count : 0L) AS out_count;
ordered_combined_dist = ORDER combined_dist BY degree ASC;
STORE ordered_combined_dist INTO '$OUT_DIR/degree_dist' USING PigStorage('\t');

-- 11. In-degree distribution with LOG10 built-in function (for log-log analysis)
in_dist_log10 = FOREACH in_deg_dist GENERATE
    degree AS degree,
    in_count AS node_count,
    LOG10((double)(degree + 1L)) AS log10_degree_plus1;
ordered_in_log10 = ORDER in_dist_log10 BY degree ASC;
STORE ordered_in_log10 INTO '$OUT_DIR/in_degree_distribution' USING PigStorage('\t');
