-- Apache Pig Degree & Distribution Analysis (Member 2)
-- Uses 9 Pig operators: LOAD, FILTER, FOREACH, GROUP, JOIN, ORDER, LIMIT, DISTINCT, SPLIT
-- Plus built-in functions: COUNT, LOG10

SET job.name 'BDA-P8-Pig-Degree-Analysis';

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

-- 6. ORDER + LIMIT: Top 20 pages by In-Degree
ordered_in = ORDER in_degrees BY in_degree DESC;
top20_in = LIMIT ordered_in 20;
STORE top20_in INTO '$OUT_DIR/top20_in_degree' USING PigStorage('\t');

-- 7. ORDER + LIMIT: Top 20 pages by Out-Degree
ordered_out = ORDER out_degrees BY out_degree DESC;
top20_out = LIMIT ordered_out 20;
STORE top20_out INTO '$OUT_DIR/top20_out_degree' USING PigStorage('\t');

-- 8. FULL OUTER JOIN to combine In-Degree and Out-Degree per node
joined_deg = JOIN in_degrees BY node_id FULL OUTER, out_degrees BY node_id;
node_degrees = FOREACH joined_deg GENERATE
    (in_degrees::node_id IS NOT NULL ? in_degrees::node_id : out_degrees::node_id) AS node_id,
    (in_degrees::in_degree IS NOT NULL ? in_degrees::in_degree : 0L) AS in_degree,
    (out_degrees::out_degree IS NOT NULL ? out_degrees::out_degree : 0L) AS out_degree;

-- 9. SPLIT nodes into Dangling (out_degree == 0) vs Active (out_degree > 0)
SPLIT node_degrees INTO dangling_nodes IF out_degree == 0L, active_nodes IF out_degree > 0L;
dangling_grp = GROUP dangling_nodes ALL;
dangling_cnt = FOREACH dangling_grp GENERATE 'dangling_nodes' AS metric, COUNT(dangling_nodes) AS total;
STORE dangling_cnt INTO '$OUT_DIR/dangling_count' USING PigStorage('\t');

-- 10. Degree distribution (count of nodes at each in_degree, plus log10(degree) for plotting)
dist_grp = GROUP in_degrees BY in_degree;
in_degree_dist = FOREACH dist_grp GENERATE
    group AS degree,
    COUNT(in_degrees) AS node_count,
    LOG10((double)(group + 1L)) AS log10_degree_plus1;
ordered_dist = ORDER in_degree_dist BY degree ASC;
STORE ordered_dist INTO '$OUT_DIR/in_degree_distribution' USING PigStorage('\t');
