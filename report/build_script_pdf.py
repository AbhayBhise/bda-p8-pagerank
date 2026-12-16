#!/usr/bin/env python3
"""
Builds a cleanly formatted PDF (report/BDA_P8_Speaker_Script_and_Reference.pdf) containing:
  1. Deep-dive explanation of Slide 6 (DegreeCountDriver, Combiner, Shuffle Reduction) w.r.t.
     dataset, implementation, problem statement P8, and Q1-Q5.
  2. Complete 16-slide Speaker Script distributed across all 4 teammates by contribution.
  3. Complete Q&A Reference Appendix of prompts & responses from the requested point onward
     (excluding the excluded PPT-teammate prompt).
"""

import base64
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent.parent
OUT_HTML = ROOT / "report" / "BDA_P8_Speaker_Script_and_Reference.html"
OUT_PDF = ROOT / "report" / "BDA_P8_Speaker_Script_and_Reference.pdf"
ARCH_PNG = ROOT / "viz" / "charts" / "00_system_architecture.png"


HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>BDA P8 — Speaker Script, Slide 6 Deep Dive &amp; Technical Q&amp;A Reference</title>
  <style>
    @page { size: A4; margin: 16mm 15mm; }
    body {
      font-family: 'Segoe UI', Calibri, Arial, sans-serif;
      color: #0f172a;
      line-height: 1.5;
      font-size: 10pt;
      margin: 0;
      padding: 0;
    }
    h1 {
      font-size: 18pt;
      color: #0f172a;
      border-bottom: 2.5px solid #0369a1;
      padding-bottom: 6px;
      margin: 0 0 8px 0;
    }
    h2 {
      font-size: 13pt;
      color: #0369a1;
      border-bottom: 1px solid #cbd5e1;
      padding-bottom: 4px;
      margin: 20px 0 10px 0;
      page-break-after: avoid;
    }
    h3 {
      font-size: 10.8pt;
      color: #0f172a;
      margin: 12px 0 4px 0;
      page-break-after: avoid;
    }
    p, li { margin: 4px 0; }
    ul, ol { margin: 4px 0 8px 18px; padding: 0; }
    code {
      font-family: Consolas, 'Courier New', monospace;
      font-size: 8.8pt;
      background: #f1f5f9;
      padding: 1px 4px;
      border-radius: 3px;
    }
    pre {
      font-family: Consolas, 'Courier New', monospace;
      font-size: 8.3pt;
      background: #f8fafc;
      border: 1px solid #cbd5e1;
      border-radius: 5px;
      padding: 8px 10px;
      white-space: pre-wrap;
      margin: 6px 0 10px 0;
    }
    .meta { color: #475569; font-size: 9.2pt; margin-bottom: 14px; }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 8px 0 14px 0;
      font-size: 8.8pt;
    }
    th, td {
      border: 1px solid #cbd5e1;
      padding: 5px 7px;
      text-align: left;
      vertical-align: top;
    }
    th { background: #0f172a; color: #ffffff; font-weight: 600; }
    tr:nth-child(even) td { background: #f8fafc; }
    .slide-card {
      border: 1px solid #cbd5e1;
      border-left: 4px solid #0369a1;
      border-radius: 5px;
      padding: 8px 12px;
      margin: 8px 0 10px 0;
      background: #ffffff;
      page-break-inside: avoid;
    }
    .slide-meta {
      font-size: 8.5pt;
      font-weight: 700;
      color: #0369a1;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }
    .slide-title {
      font-size: 10.5pt;
      font-weight: 700;
      color: #0f172a;
      margin: 2px 0 5px 0;
    }
    .qa-box {
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      padding: 9px 12px;
      margin: 10px 0 12px 0;
      background: #ffffff;
    }
    .prompt-q {
      background: #f0f9ff;
      border-left: 3.5px solid #0369a1;
      padding: 6px 10px;
      font-weight: 600;
      color: #0f172a;
      margin-bottom: 8px;
      font-size: 9.5pt;
    }
    .page-break { page-break-before: always; }
  </style>
</head>
<body>

  <h1>BDA Project P8 — Presentation Script &amp; Technical Reference</h1>
  <div class="meta">
    <strong>Project:</strong> Web Page Ranking (PageRank) on SNAP <code>web-Google</code> (875,713 Nodes, 5,105,039 Edges) &bull;
    <strong>Deck:</strong> <code>report/BDA_P8_Presentation.pptx</code> (16 Slides)
  </div>

  <!-- =================================================================== -->
  <h2>Part 1: What Slide 6 (DegreeCountDriver &amp; Combiner) Actually Means</h2>
  <!-- =================================================================== -->
  <p>Slide 6 explains our first Java MapReduce job (<code>DegreeCountDriver.java</code>) and why its <strong>Combiner</strong> cuts network traffic by up to <strong>92.61%</strong>. Here is what every metric on that slide means in four exact contexts:</p>

  <div class="slide-card">
    <div class="slide-title">1. With Respect to Our Dataset (<code>web-Google</code>)</div>
    <p>In <code>web-Google</code>, every line is one hyperlink <code>u -&gt; v</code>. Across the full dataset there are <strong>5,105,039 hyperlinks</strong> connecting <strong>875,713 unique web pages</strong>. Because a link has two ends (the page sending the link and the page receiving it), each line creates two counts: +1 out-degree for <code>u</code> and +1 in-degree for <code>v</code>. Popular hub pages like node <code>537039</code> appear in 6,326 lines—so without optimization, the same node ID would be sent across the network thousands of times.</p>
  </div>

  <div class="slide-card">
    <div class="slide-title">2. With Respect to Our Java Implementation (<code>DegreeCountDriver.java</code>)</div>
    <ul>
      <li><strong><code>DegreeMapper</code>:</strong> Reads each edge <code>(u, v)</code>, ignores <code>#</code> comments, and emits <code>(u, "0\\t1")</code> and <code>(v, "1\\t0")</code>. On the 10K sample (67,666 edges), that produces <code>2 &times; 67,666 = 135,332</code> map output records.</li>
      <li><strong><code>DegreeCombiner</code> (Map-Side Pre-Aggregation):</strong> Before data leaves the Mapper machine over the network (the <em>Shuffle</em> phase), the Combiner adds up all <code>(in, out)</code> pairs for the same node locally. On the 10K sample, <strong>135,332</strong> records collapse into <strong>10,000</strong> records—a <strong>92.61%</strong> drop in network traffic. On the full dataset, <strong>11,765,430</strong> map output records collapse into <strong>2,431,065</strong> combine output records (<strong>79.34%</strong> reduction).</li>
      <li><strong><code>NodeHashPartitioner</code>:</strong> Uses <code>(key.hashCode() &amp; Integer.MAX_VALUE) % numPartitions</code> so node IDs distribute evenly across Reducers without negative-hash errors.</li>
      <li><strong><code>DegreeReducer</code> &amp; <code>GraphCounters</code>:</strong> Produces the final <code>node_id \\t in_degree \\t out_degree</code> file and records exact global counters: <code>NODES_TOTAL = 875,713</code> and <code>DANGLING_NODES = 136,259</code>.</li>
    </ul>
  </div>

  <div class="slide-card">
    <div class="slide-title">3. With Respect to Our Problem Statement (P8) &amp; Exam Rules</div>
    <p>The Computer Engineering (CE) exam rules explicitly require Java MapReduce with at least 2 jobs, 1 Combiner, and 1 Partitioner or Counters. <code>DegreeCountDriver</code> fulfills the Combiner, Partitioner, and Counters requirements while generating the exact degree table needed before PageRank begins.</p>
  </div>

  <div class="slide-card">
    <div class="slide-title">4. Relation to Our 5 Exam Questions (Q1–Q5)</div>
    <ul>
      <li><strong>Q1 (Top-20 PageRank vs. In-Degree):</strong> Supplies the <code>in_degree</code> and <code>out_degree</code> columns joined with PageRank scores in <code>top20_pagerank.csv</code>.</li>
      <li><strong>Q2 (Pages with No Outgoing Links):</strong> Directly counts <code>DANGLING_NODES = 136,259</code> (matching Hive SQL 136,259).</li>
      <li><strong>Q3 (Degree Distribution):</strong> Computes the exact per-node degree values independently cross-checked by Pig and Hive.</li>
      <li><strong>Q4 &amp; Q5 (Convergence &amp; NetworkX):</strong> Establishes the exact node count (<code>N = 875,713</code> full / <code>10,000</code> sample) and edge count (<code>5,105,039</code> / <code>67,666</code>) required for PageRank normalization.</li>
    </ul>
  </div>

  <!-- =================================================================== -->
  <h2 class="page-break">Part 2: Complete 12-Slide Speaker Script (Distributed by Teammate)</h2>
  <!-- =================================================================== -->
  <p><em>Note: The 12 slides are intentionally concise and visual. This script provides the exact technical depth, class names, and engineering justifications for each presenter to speak aloud.</em></p>
  <table>
    <thead>
      <tr><th>Teammate</th><th>Role / Module</th><th>Assigned Slides</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Abhay Avinash Bhise (Member 1)</strong></td><td>Tech Lead — Architecture, Java MapReduce &amp; Integration</td><td>Slides 1, 2, 5, 6 (MapReduce)</td></tr>
      <tr><td><strong>Vedant Kishor Ingle (Member 2)</strong></td><td>Data Engineering — SNAP Dataset, HDFS &amp; Apache Pig</td><td>Slides 4, 6 (Pig), 8</td></tr>
      <tr><td><strong>Disha Pandurang Satpute (Member 3)</strong></td><td>Data Warehousing &amp; Validation — Hive, NetworkX &amp; Scale Tests</td><td>Slides 6 (Hive), 10, 11</td></tr>
      <tr><td><strong>Pranita Pramod Joshi (Member 4)</strong></td><td>Visualization &amp; Reporting — Charts, Dashboard &amp; PDF Report</td><td>Slides 3, 7, 9, 12</td></tr>
    </tbody>
  </table>

  <div class="slide-card">
    <div class="slide-meta">Slide 1 &bull; Speaker: Abhay Bhise (Member 1 — Tech Lead)</div>
    <div class="slide-title">Cover — Web Page Ranking (PageRank) Using Big Data Technologies</div>
    <p>"Good morning everyone. We are presenting our Big Data Analytics project under Problem Statement P8: Web Page Ranking using PageRank, guided by Mrs. Suvidha Shah. Our team—Abhay, Disha, Pranita, and Vedant—implemented and verified an end-to-end pipeline on the Stanford SNAP <code>web-Google</code> dataset of 875,713 pages and 5.1 million directed hyperlinks."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 2 &bull; Speaker: Abhay Bhise (Member 1 — Tech Lead)</div>
    <div class="slide-title">Contents (Agenda)</div>
    <p>"Our presentation covers six parts: first, the problem definition and five analytical objectives; second, dataset preprocessing and HDFS verification; third, our containerized system architecture; fourth, the distributed processing stack across Java MapReduce, Pig, and Hive; fifth, our findings for Questions 1 through 5; and finally, scale benchmarking and conclusions."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 3 &bull; Speaker: Pranita Joshi (Member 4 — Viz &amp; Reporting)</div>
    <div class="slide-title">Chapter 1 — Aim, Motivation &amp; Five Analytical Questions</div>
    <p>"Why do we use PageRank instead of simply counting incoming links? Because raw in-degree treats every link as equal—meaning a page with thousands of low-quality links could outrank a genuinely authoritative page. PageRank models a random web surfer with a damping factor <code>d = 0.85</code>, propagating importance recursively from linking pages and redistributing rank from dead-end pages so total probability stays 1.0. Our five objectives on the right directly correspond to the five P8 questions we will answer with verified data."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 4 &bull; Speaker: Vedant Ingle (Member 2 — Data Engineering)</div>
    <div class="slide-title">Dataset &amp; HDFS Storage Verification</div>
    <p>"I handled data preparation and HDFS setup. In <code>download_and_prepare.py</code>, we downloaded SNAP <code>web-Google.txt.gz</code> (20.19 MB), stripped all <code>#</code> comment headers, and produced 5,105,039 clean tab-separated edges across 875,713 nodes. For our 10,000-node sample, instead of naive line truncation—which breaks graph connectivity—we ran Breadth-First Search from a fixed seed and kept all 67,666 induced edges, preserving real cycles and 1,763 dangling nodes. In HDFS (<code>setup_hdfs.sh</code>), we created 6 directories under <code>/bda/p8/</code>, proved physical replication 1 &rarr; 2 using <code>hdfs dfs -setrep -w 2</code> across two DataNodes, split the 67 MB file into two blocks using a custom 64 MB block size (<code>-D dfs.blocksize=67108864</code>) vs. 1 block at 128 MB, and verified status HEALTHY with 0 corrupt blocks via <code>hdfs fsck</code>."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 5 &bull; Speaker: Abhay Bhise (Member 1 — Tech Lead)</div>
    <div class="slide-title">System Architecture &amp; Component Justification</div>
    <img src="__ARCH_IMG__" alt="System Architecture Diagram" style="width:100%; border:1px solid #cbd5e1; border-radius:4px; margin:6px 0 8px 0;" />
    <p>"Slide 5 shows our end-to-end architecture inside a 9-container Docker Compose cluster. Here is what each component does and why we chose it:</p>
    <ul>
      <li><strong>1 &amp; 2. SNAP Dataset &amp; Python Preprocessing:</strong> Cleans <code>#</code> headers that would break MapReduce/Pig parsers and builds the connected 10K BFS sample for fast iteration.</li>
      <li><strong>3. HDFS Storage Layer (NameNode :9870 + 2 DataNodes):</strong> Acts as our single shared integration bus under <code>/bda/p8/</code> so Java MapReduce, Pig, and Hive share data without manual conversions.</li>
      <li><strong>4A. Java MapReduce:</strong> Chosen for iterative graph computation and CE compliance—giving full control over the map-side <code>DegreeCombiner</code>, <code>NodeHashPartitioner</code>, dangling-mass redistribution, and 10<sup>9</sup>-scaled counters.</li>
      <li><strong>4B. Apache Pig 0.17:</strong> Chosen for concise high-level ETL—computing Top-20 degrees and 706 degree bins in 9 operators.</li>
      <li><strong>4C. Apache Hive 2.3.2 (PostgreSQL Metastore):</strong> Chosen for SQL warehousing—demonstrating External, Managed, Partitioned, and SNAPPY ORC tables (55.31% space savings) plus relational JOINs.</li>
      <li><strong>5 &amp; 6. NetworkX, Scale Tests &amp; Deliverables:</strong> Validates 10K math against NetworkX (Spearman &rho; = 0.99989), benchmarks 10K vs. Full runtime, and feeds our 5 Matplotlib charts, SlatePulse dashboard, PDF report, and presentation."</li>
    </ul>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 6 &bull; Speakers: Abhay (MapReduce), Vedant (Pig), Disha (Hive)</div>
    <div class="slide-title">Core Implementation — Java MapReduce, Apache Pig &amp; Apache Hive</div>
    <ul>
      <li><strong>Abhay (Java MapReduce):</strong> "Our Java Maven project has two drivers. First, <code>DegreeCountDriver</code> uses <code>DegreeCombiner</code> to pre-aggregate (in, out) tuples on the mapper—cutting shuffle records by 92.61% on 10K (135,332 &rarr; 10,000) and 79.34% on full (11.77M &rarr; 2.43M)—with <code>NodeHashPartitioner</code> and <code>GraphCounters</code>. Second, <code>PageRankDriver</code> runs 10 iterations (<code>d = 0.85</code>), redistributing total dangling mass every round so final scores sum to 0.999998720. All logic is verified by 3 JUnit 5 + Mockito unit tests."</li>
      <li><strong>Vedant (Apache Pig):</strong> "In <code>degree_analysis.pig</code> running in YARN MapReduce mode, we chained 9 operators—<code>LOAD</code>, <code>FILTER</code>, <code>DISTINCT</code>, <code>GROUP</code>, <code>FOREACH</code>, <code>ORDER</code>, <code>LIMIT</code>, <code>JOIN FULL OUTER</code>, and <code>SPLIT</code>—along with <code>COUNT</code> and <code>LOG10</code> to export Top-20 in/out-degree and 706 degree bins."</li>
      <li><strong>Disha (Apache Hive):</strong> "In <code>p8_analytics.hql</code> via Beeline, we built external tables over raw edges and MapReduce PageRank outputs, a managed text table (67.0 MB), a SNAPPY-compressed ORC table (30.0 MB—55.31% smaller), and a partitioned table (<code>dataset_scope = 'full' / 'sample'</code>) to execute SQL JOIN + GROUP BY analytics."</li>
    </ul>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 7 &bull; Speaker: Pranita Joshi (Member 4 — Viz &amp; Reporting)</div>
    <div class="slide-title">Findings — Question 1: Top-20 PageRank vs. Top-20 In-Degree</div>
    <p>"To answer Question 1, we joined MapReduce PageRank scores with degree counts in Hive. Only 15 out of 20 pages overlap between the two lists. Notice that node 537039 has the highest raw in-degree at 6,326 links, yet ranks #4 in PageRank (<code>8.997e-04</code>). Meanwhile, node 597621 has 5,354 links but takes #1 in PageRank (<code>9.226e-04</code>) because higher-authority pages link to it. Five pages—486980, 425770, 908351, 7314, and 691633—enter Top-20 PageRank solely through link quality."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 8 &bull; Speaker: Vedant Ingle (Member 2 — Data Engineering)</div>
    <div class="slide-title">Findings — Questions 2 &amp; 3: Dangling Pages &amp; Degree Distribution</div>
    <p>"For Question 2, Hive SQL, Pig <code>SPLIT</code>, and Java <code>GraphCounters</code> all independently confirmed that 136,259 out of 875,713 pages—15.5598% of the graph—have zero outgoing links. Even dead-end pages can rank high: node 885605 has 0 out-links and 4,847 in-links, ranking #18. For Question 3, plotting Pig's 706 degree bins on logarithmic X and Y axes shows a classic heavy-tailed power-law distribution: 286,895 pages have in-degree 1 and 161,168 have in-degree 0, while rare hubs reach 6,326 in-links and 456 out-links."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 9 &bull; Speaker: Pranita Joshi (Member 4 — Viz &amp; Reporting)</div>
    <div class="slide-title">Findings — Question 4: Iterative Convergence Speed</div>
    <p>"For Question 4, we tracked the L1 rank delta—the sum of absolute score changes across all 875,713 pages—using a 10<sup>9</sup>-scaled Hadoop counter at every iteration. As shown on the logarithmic curve, L1 delta drops exponentially from 0.87685 at Iteration 1 to 0.05497 at Iteration 5 and 0.01126 at Iteration 10—a 98.7% reduction—while dangling mass stabilizes at 0.07735."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 10 &bull; Speaker: Disha Satpute (Member 3 — DW &amp; Validation)</div>
    <div class="slide-title">Findings — Question 5: 10K Sample Validation Against Python NetworkX</div>
    <p>"To prove our distributed Java PageRank math is exact, Question 5 compares our 10,000-node MapReduce output against Python's <code>networkx.pagerank(G, alpha=0.85, tol=1e-9)</code>. Across all 10,000 nodes and 67,666 edges, we achieved a Spearman rank correlation of 0.99989, Pearson correlation of 0.999596, total L1 error of 0.019841, and a 20 out of 20 match on the Top-20 rankings."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 11 &bull; Speaker: Disha Satpute (Member 3 — DW &amp; Validation)</div>
    <div class="slide-title">Scale Benchmark — 10K Sample vs. Full Dataset</div>
    <p>"Our scale benchmark in <code>scale_test.sh</code> timed the exact same Java MapReduce pipeline on the 10K sample versus the full dataset on YARN. Total runtime went from 290 seconds (23s degrees + 267s PageRank) on 67,666 edges to 567 seconds (39s degrees + 528s PageRank) on 5,105,039 edges. Growing the graph 75.4 times in edges increased total runtime by only 1.96 times because fixed YARN container startup overhead amortizes at scale."</p>
  </div>

  <div class="slide-card">
    <div class="slide-meta">Slide 12 &bull; Speaker: Pranita Joshi (Member 4 — Viz &amp; Reporting)</div>
    <div class="slide-title">Conclusion, Team Contributions &amp; References</div>
    <p>"In conclusion, our team built a reproducible, unit-tested, and cross-validated Big Data pipeline answering all five P8 questions with exact parity across MapReduce, Pig, Hive, and NetworkX. Every metric and chart is compiled into our final PDF report and interactive SlatePulse dashboard. Thank you—we are ready for your questions."</p>
  </div>

  <!-- =================================================================== -->
  <h2 class="page-break">Part 3: Chat Prompts &amp; Technical Q&amp;A Reference</h2>
  <!-- =================================================================== -->

  <div class="qa-box">
    <div class="prompt-q">Prompt 1: explain these directories in HDFS, fsck output, a replication change, one non-default block size, and where exactly in code we have implemented it and what they are used for how they function, when to use which functionallity</div>
    <p>All four HDFS requirements are implemented in <code>hdfs/setup_hdfs.sh</code> and verified in <code>hdfs/evidence/</code>:</p>
    <ul>
      <li><strong>HDFS Directories (<code>hdfs/setup_hdfs.sh#L19-L25</code>):</strong> Created 6 directories (<code>/bda/p8/raw/full</code>, <code>/bda/p8/raw/sample</code>, <code>/bda/p8/raw/blocksize_test</code>, <code>/bda/p8/output</code>, <code>/bda/p8/pig</code>, <code>/bda/p8/hive</code>). Directories live in NameNode RAM metadata; separating raw inputs from tool outputs prevents Hive/MR from reading unintended files.</li>
      <li><strong><code>hdfs fsck</code> Output (<code>hdfs/setup_hdfs.sh#L63-L70</code> &rarr; <code>hdfs/evidence/fsck_output.txt</code>):</strong> Command <code>hdfs fsck /bda/p8/raw -files -blocks -locations</code> queries NameNode metadata and DataNode block reports. Verified <code>Status: HEALTHY</code> across 2 DataNodes, 4 blocks, 0 missing/corrupt blocks in 46 ms. Use after startup/restarts or to prove block placement.</li>
      <li><strong>Replication Change (<code>hdfs/setup_hdfs.sh#L48-L61</code> &rarr; <code>hdfs/evidence/replication_change.txt</code>):</strong> Uploaded <code>web-Google-10k.txt</code> with <code>rep=1</code>, then ran <code>hdfs dfs -setrep -w 2</code>. NameNode scheduled a DataNode-to-DataNode copy until <code>Live_repl=2</code> across <code>172.18.0.4</code> and <code>172.18.0.11</code>. Increase replication for fault tolerance &amp; data locality; decrease to save disk on temp files.</li>
      <li><strong>Non-Default Block Size (<code>hdfs/setup_hdfs.sh#L31-L46</code> &rarr; <code>hdfs/evidence/blocksize_64m.txt</code>):</strong> Uploaded <code>web-Google.txt</code> (70,274,887 B) with <code>-D dfs.blocksize=67108864</code> (64 MB) vs default 128 MB. At 128 MB it uses 1 block; at 64 MB it splits into 2 blocks (64 MB + 3.02 MB). Smaller blocks increase MapReduce split parallelism; larger blocks reduce NameNode metadata overhead on multi-GB files.</li>
    </ul>
  </div>

  <div class="qa-box">
    <div class="prompt-q">Prompt 2: how to do all the setup manually, also tell me the tech stack first, and how all the questions are answered</div>
    <p><strong>Tech Stack:</strong> Docker 29.7.2 + Compose v5.5.0, Hadoop HDFS &amp; YARN 3.2.1, Java 8 + Maven + JUnit 5.10.2 + Mockito 4.11.0, Apache Pig 0.17.0, Apache Hive 2.3.2 + PostgreSQL 2.3.0 Metastore, Python 3.10 (NetworkX, SciPy, Pandas, Matplotlib, ReportLab), and HTML5/Tailwind/Chart.js 4.4.3.</p>
    <p><strong>Manual Cluster Setup:</strong> Bring up Compose (<code>docker compose -f infrastructure/docker-compose.yml up -d --build</code>), wait for SafeMode, build JAR (<code>mvn package</code>), run <code>download_and_prepare.py</code>, <code>setup_hdfs.sh</code>, <code>run_member1_mr.sh</code>, <code>pig -x mapreduce .../degree_analysis.pig</code>, <code>beeline .../p8_analytics.hql</code>, <code>export_hive_outputs.sh</code>, <code>networkx_pagerank.py</code>, <code>scale_test.sh</code>, <code>generate_charts.py</code>, and <code>build_report.py</code>.</p>
    <p><strong>How Q1–Q5 Are Answered:</strong> Q1 via MR+Hive join (15/20 overlap; <code>597621</code> #1 PR vs <code>537039</code> #1 In-Deg); Q2 via Hive/Pig/MR (<code>136,259</code> / <code>875,713</code> = 15.5598% dangling); Q3 via Pig 706 bins + log-log plot; Q4 via <code>L1_DELTA_SCALED</code> counter (`0.876854` &rarr; `0.011259`); Q5 via <code>networkx_pagerank.py</code> (Spearman &rho; = 0.99989, 20/20 overlap).</p>
  </div>

  <div class="qa-box">
    <div class="prompt-q">Prompt 3: once list all tasks done and assigned to all the members</div>
    <ul>
      <li><strong>Member 1 (Tech Lead):</strong> <code>infrastructure/</code>, <code>mapreduce/</code>, <code>scripts/</code>, <code>docs/</code>, <code>teammate-prompts/</code> — Docker cluster, Java MR jobs + JUnit 5 tests, 28 YARN runs, <code>DECISION_LOG.md</code>, PR merges, 4-view dashboard, speaker script &amp; PPT.</li>
      <li><strong>Member 2 (Data Eng):</strong> <code>data/</code>, <code>hdfs/</code>, <code>pig/</code> — SNAP download &amp; 10K BFS sample, HDFS 6 dirs / <code>fsck</code> / <code>setrep</code> / 64 MB test, Pig 9 operators + <code>LOG10</code> exports.</li>
      <li><strong>Member 3 (DW &amp; Val):</strong> <code>hive/</code>, <code>validation/</code>, <code>benchmarks/</code> — Hive External/Managed/ORC/Partitioned tables + SQL joins, NetworkX 10K validation, 10K vs Full scale benchmarks.</li>
      <li><strong>Member 4 (Viz &amp; Report):</strong> <code>viz/</code>, <code>dashboard/</code>, <code>report/</code> — 5 Matplotlib 300-DPI charts, SlatePulse dashboard, and compiled final PDF report.</li>
    </ul>
  </div>

  <div class="qa-box">
    <div class="prompt-q">Prompt 4: i mean if i want to implement this problem statement completely manually without any ai, then what are the standard steps from where to download required things, how to set them up, how to do integrations or what is the implementation flow</div>
    <p><strong>Downloads:</strong> OpenJDK 8, Maven, Hadoop 3.2.1, Pig 0.17.0, Hive 2.3.2 from <code>archive.apache.org</code>; Python 3.10 + libraries; SNAP <code>web-Google.txt.gz</code> from <code>snap.stanford.edu/data/web-Google.html</code>.</p>
    <p><strong>Setup:</strong> Configure passwordless SSH, set <code>JAVA_HOME</code>/<code>HADOOP_HOME</code>/<code>PIG_HOME</code>/<code>HIVE_HOME</code>, configure <code>core-site.xml</code>, <code>hdfs-site.xml</code>, <code>mapred-site.xml</code>, <code>yarn-site.xml</code>, run <code>hdfs namenode -format</code>, <code>start-dfs.sh</code>, <code>start-yarn.sh</code>, initialize Hive schema, and start <code>hiveserver2</code>.</p>
    <p><strong>Integration Flow:</strong> Python prepares clean TSVs &rarr; HDFS stores inputs &rarr; Java MapReduce reads HDFS &amp; writes degree/PageRank TSVs &rarr; Pig reads raw HDFS edges &rarr; Hive mounts both raw edges and MapReduce outputs via <code>EXTERNAL TABLE</code>s &rarr; Python validates 10K sample with NetworkX, records scale times, and plots charts.</p>
  </div>

  <div class="qa-box">
    <div class="prompt-q">Prompt 5: i tried the dataset url but it shows Not Found</div>
    <p>Extra descriptive text from the Word document had been pasted into the URL. Use only the clean URLs: dataset page <code>https://snap.stanford.edu/data/web-Google.html</code> or direct archive <code>https://snap.stanford.edu/data/web-Google.txt.gz</code>.</p>
  </div>

  <div class="qa-box">
    <div class="prompt-q">Prompt 6: generate a smart ppt that doesn't look ai generated, minimal, formal, 16-17 slides, covering rubrics and P8 questions</div>
    <p>Generated <code>report/BDA_P8_Presentation.pptx</code> (16 slides, 1,633,541 bytes) via <code>report/build_ppt.py</code> using a clean off-white/navy Swiss-academic layout, all 5 embedded Matplotlib charts, verified tables from <code>output/summary/</code>, and complete answers + proof of correctness for Q1–Q5.</p>
  </div>

  <div class="qa-box">
    <div class="prompt-q">Prompt 7: what is bfs subgraph? What is full graph node, full graph edge and what does directed hyperlinks mean? And all such small terminologies you added in the PPT.</div>
    <ul>
      <li><strong>Full Graph Nodes (875,713) &amp; Edges (5,105,039):</strong> Each node is one web page; each edge is one directed (one-way) hyperlink <code>from_node -&gt; to_node</code>.</li>
      <li><strong>Induced BFS Subgraph (10,000 nodes, 67,666 edges):</strong> Breadth-First Search collects 10,000 connected pages layer-by-layer from a seed, then keeps all original edges where both endpoints are inside those 10,000 pages—preserving cycles and dead-end sinks unlike naive line truncation.</li>
      <li><strong>Dangling Nodes / Mass:</strong> Pages with <code>out_degree = 0</code> (136,259 pages = 15.56%); their rank mass is collected and redistributed uniformly (<code>+ d * M_dangling / N</code>) so total PageRank stays 1.0.</li>
      <li><strong>L1 Delta, Spearman &rho;, Pearson r:</strong> L1 delta measures per-iteration rank change (<code>0.876854 &rarr; 0.011259</code>); Spearman &rho; (<code>0.99989</code>) measures rank-order parity and Pearson r (<code>0.999596</code>) measures linear score parity against NetworkX.</li>
      <li><strong>Combiner Shuffle Reduction, ORC &amp; Partitioning:</strong> Combiner pre-aggregates map outputs locally (92.61% / 79.34% reduction); SNAPPY ORC stores binary columnar data (55.31% smaller than text); Partitioned tables split folders by <code>dataset_scope</code> for partition pruning.</li>
    </ul>
  </div>

</body>
</html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    arch_b64 = base64.b64encode(ARCH_PNG.read_bytes()).decode("ascii")
    rendered = HTML_CONTENT.replace("__ARCH_IMG__", f"data:image/png;base64,{arch_b64}")
    OUT_HTML.write_text(rendered, encoding="utf-8")

    edge = shutil.which("msedge") or r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if not Path(edge).exists():
        raise FileNotFoundError(f"Microsoft Edge not found at {edge}")

    cmd = [
        edge,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        OUT_HTML.as_uri(),
    ]
    subprocess.run(cmd, check=True)
    print(f"[pdf] Generated {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
