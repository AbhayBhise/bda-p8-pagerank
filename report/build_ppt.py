#!/usr/bin/env python3
"""
Generate a minimal, formal 16-slide PowerPoint presentation (report/BDA_P8_Presentation.pptx)
directly from verified output/summary/ artifacts and viz/charts/*.png.
"""

import csv
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = ROOT / "output" / "summary"
CHARTS = ROOT / "viz" / "charts"
OUT_PPT = ROOT / "report" / "BDA_P8_Presentation.pptx"

# Minimal Swiss-academic palette
BG_COLOR = RGBColor(0xF8, 0xFA, 0xFC)       # Warm off-white paper
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)        # Crisp white
NAVY = RGBColor(0x0F, 0x17, 0x2A)           # Primary text / dark header
SLATE = RGBColor(0x47, 0x55, 0x69)          # Secondary body text
MUTED = RGBColor(0x64, 0x74, 0x8B)          # Captions / footers
ACCENT = RGBColor(0x03, 0x69, 0xA1)         # Deep academic blue
BORDER = RGBColor(0xCB, 0xD5, 0xE1)         # 1pt hairline border
SOFT_BLUE = RGBColor(0xF0, 0xF9, 0xFF)      # Subtle callout tint
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)        # Table zebra

FONT_MAIN = "Calibri"
FONT_MONO = "Consolas"


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def set_slide_bg(slide, color=BG_COLOR) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, kicker: str, title: str, slide_num: int, total_slides: int = 16) -> None:
    set_slide_bg(slide)
    # Top thin accent rule
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.42), Inches(0.45), Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    # Kicker
    kbox = slide.shapes.add_textbox(Inches(1.2), Inches(0.32), Inches(9.5), Inches(0.28))
    ktf = kbox.text_frame
    ktf.margin_left = ktf.margin_top = ktf.margin_right = ktf.margin_bottom = 0
    kp = ktf.paragraphs[0]
    kp.text = kicker.upper()
    kp.font.name = FONT_MAIN
    kp.font.size = Pt(10)
    kp.font.bold = True
    kp.font.color.rgb = ACCENT

    # Main Slide Title (assertive takeaway)
    tbox = slide.shapes.add_textbox(Inches(0.65), Inches(0.62), Inches(12.0), Inches(0.55))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
    tp = ttf.paragraphs[0]
    tp.text = title
    tp.font.name = FONT_MAIN
    tp.font.size = Pt(22)
    tp.font.bold = True
    tp.font.color.rgb = NAVY

    # Subtle divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.22), Inches(12.03), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    # Footer
    fbox = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10.0), Inches(0.28))
    ftf = fbox.text_frame
    ftf.margin_left = ftf.margin_top = 0
    fp = ftf.paragraphs[0]
    fp.text = "BDA End-Semester Project  |  Problem Statement P8: Web Page Ranking (SNAP web-Google)"
    fp.font.name = FONT_MAIN
    fp.font.size = Pt(9)
    fp.font.color.rgb = MUTED

    nbox = slide.shapes.add_textbox(Inches(11.5), Inches(7.05), Inches(1.18), Inches(0.28))
    ntf = nbox.text_frame
    ntf.margin_right = ntf.margin_top = 0
    np = ntf.paragraphs[0]
    np.text = f"{slide_num} / {total_slides}"
    np.alignment = PP_ALIGN.RIGHT
    np.font.name = FONT_MONO
    np.font.size = Pt(9)
    np.font.color.rgb = MUTED


def add_card(slide, left: float, top: float, width: float, height: float, bg=CARD_BG, border=BORDER):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.02
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = border
    card.line.width = Pt(1)
    return card


def add_bullets(slide, left: float, top: float, width: float, height: float,
                heading: str | None, items: list[tuple[str, str]], font_size: int = 12) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    first = True
    if heading:
        p = tf.paragraphs[0]
        p.text = heading
        p.font.name = FONT_MAIN
        p.font.size = Pt(font_size + 2)
        p.font.bold = True
        p.font.color.rgb = NAVY
        p.space_after = Pt(8)
        first = False

    for lead, body in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(6)
        p.line_spacing = 1.18

        r1 = p.add_run()
        r1.text = f"•  {lead}: " if lead else "•  "
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(font_size)
        r1.font.bold = True
        r1.font.color.rgb = NAVY

        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = SLATE


def add_table(slide, left: float, top: float, width: float, height: float,
              headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None,
              font_size: int = 10) -> None:
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_MAIN
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = CARD_BG

    for r_idx, row in enumerate(rows):
        bg = CARD_BG if r_idx % 2 == 0 else ROW_ALT
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT_MAIN
            p.font.size = Pt(font_size)
            p.font.color.rgb = NAVY if c_idx == 0 else SLATE


def add_kpi(slide, left: float, top: float, width: float, height: float, label: str, value: str, sub: str) -> None:
    add_card(slide, left, top, width, height)
    box = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.28))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.text = label.upper()
    p1.font.name = FONT_MAIN
    p1.font.size = Pt(9)
    p1.font.bold = True
    p1.font.color.rgb = MUTED

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.name = FONT_MONO
    p2.font.size = Pt(20)
    p2.font.bold = True
    p2.font.color.rgb = ACCENT
    p2.space_before = Pt(4)
    p2.space_after = Pt(2)

    p3 = tf.add_paragraph()
    p3.text = sub
    p3.font.name = FONT_MAIN
    p3.font.size = Pt(10)
    p3.font.color.rgb = SLATE


def main() -> None:
    # Load verified data from disk
    dangling = read_json(SUMMARY / "dangling_summary.json")
    nx_val = read_json(SUMMARY / "networkx_validation.json")
    scale = read_json(SUMMARY / "scale_benchmark.json")
    conv_rows = read_csv_rows(SUMMARY / "convergence.csv")
    top20_pr = read_csv_rows(SUMMARY / "top20_pagerank.csv")
    top20_in = read_csv_rows(SUMMARY / "top20_indegree.csv")
    top20_out = read_csv_rows(SUMMARY / "top20_outdegree.csv")
    deg_dist = read_csv_rows(SUMMARY / "degree_distribution.csv")

    in_set = {r["node_id"] for r in top20_in[:20]}
    overlap_q1 = sum(1 for r in top20_pr[:20] if r["node_id"] in in_set)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1: Title Slide (Clean Dark Navy Executive Cover)
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)
    accent_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(1.75), Inches(0.8), Inches(0.06))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = RGBColor(0x38, 0xBD, 0xF8)
    accent_bar.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(0.9), Inches(2.0), Inches(11.5), Inches(3.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.text = "BIG DATA ANALYTICS  ·  END-SEMESTER PROJECT (P8)"
    p.font.name = FONT_MAIN
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0x38, 0xBD, 0xF8)
    p.space_after = Pt(14)

    p2 = tf1.add_paragraph()
    p2.text = "Web Page Ranking (PageRank) on\nLarge-Scale Directed Web Graphs"
    p2.font.name = FONT_MAIN
    p2.font.size = Pt(38)
    p2.font.bold = True
    p2.font.color.rgb = CARD_BG
    p2.space_after = Pt(18)

    p3 = tf1.add_paragraph()
    p3.text = (
        f"Distributed Graph Analytics on SNAP web-Google ({dangling['total_nodes']:,} Nodes, "
        f"{scale['full_web_google']['counters']['edges_total']:,} Edges)\n"
        "Hadoop HDFS 3.2.1  ·  Java MapReduce  ·  Apache Pig 0.17  ·  Apache Hive 2.3.2  ·  Python NetworkX"
    )
    p3.font.name = FONT_MAIN
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    meta_box = s1.shapes.add_textbox(Inches(0.9), Inches(6.2), Inches(11.5), Inches(0.6))
    mp = meta_box.text_frame.paragraphs[0]
    mp.text = "Group of 4 Members (Computer Engineering)   |   Dataset Citation: Leskovec et al., SNAP web-Google (2009)"
    mp.font.name = FONT_MAIN
    mp.font.size = Pt(11)
    mp.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # -------------------------------------------------------------------------
    # SLIDE 2: Problem Statement & Analytical Objectives
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Problem Statement P8", "Why PageRank Outperforms Raw Link Counting for Web Ranking", 2)

    add_card(s2, 0.65, 1.5, 5.75, 5.2)
    add_bullets(s2, 0.9, 1.75, 5.25, 4.7, "The Core Challenge", [
        ("Limitation of In-Degree", "Counting incoming links treats every backlink equally, making raw link counts vulnerable to low-quality link farms."),
        ("Recursive Importance", "PageRank models a random web surfer (damping factor d = 0.85): a page is important if other important pages link to it."),
        ("Dead-End (Dangling) Pages", "Pages with zero outgoing links trap rank mass unless redistributed uniformly across the graph on every iteration."),
        ("Distributed Scale", "Evaluating 5.1 million edges iteratively requires fault-tolerant storage (HDFS) and parallel computation (MapReduce, Pig, Hive)."),
    ], font_size=12)

    add_card(s2, 6.65, 1.5, 6.03, 5.2, bg=SOFT_BLUE)
    add_bullets(s2, 6.9, 1.75, 5.53, 4.7, "Five Questions Addressed in This Study", [
        ("Q1 — Authority vs. Popularity", "Which 20 pages achieve the highest PageRank, and do they match the top 20 by raw in-degree?"),
        ("Q2 — Sink / Dangling Pages", "How many pages in the web graph have zero outgoing links?"),
        ("Q3 — Graph Topology", "What shape does the in-degree and out-degree distribution follow on a logarithmic scale?"),
        ("Q4 — Iterative Convergence", "How rapidly do PageRank scores stabilize across 10 MapReduce iterations?"),
        ("Q5 — Ground-Truth Verification", "Does our distributed Java MapReduce match Python NetworkX on a 10,000-node sample?"),
    ], font_size=12)

    # -------------------------------------------------------------------------
    # SLIDE 3: Dataset & Preprocessing
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Data Engineering", "SNAP web-Google Prepared Into Clean Full & 10K Connected Subgraph", 3)

    add_kpi(s3, 0.65, 1.5, 2.85, 1.3, "Full Graph Nodes", f"{dangling['total_nodes']:,}", "Unique web pages")
    add_kpi(s3, 3.71, 1.5, 2.85, 1.3, "Full Graph Edges", f"{scale['full_web_google']['counters']['edges_total']:,}", "Directed hyperlinks")
    add_kpi(s3, 6.77, 1.5, 2.85, 1.3, "10K Sample Nodes", f"{nx_val['nodes_compared']:,}", "Induced BFS subgraph")
    add_kpi(s3, 9.83, 1.5, 2.85, 1.3, "10K Sample Edges", f"{nx_val['edges']:,}", "Preserves cycles & sinks")

    add_card(s3, 0.65, 3.05, 12.03, 3.65)
    add_bullets(s3, 0.9, 3.28, 11.5, 3.2, "Preprocessing Pipeline (data/download_and_prepare.py)", [
        ("Source & Citation", "Stanford Network Analysis Project (SNAP) web-Google (https://snap.stanford.edu/data/web-Google.html), Leskovec et al. (2009); 20.19 MB compressed archive."),
        ("Header Removal & Normalization", "Stripped all '#' metadata comment lines and normalized whitespace to strict tab-separated pairs (from_node \\t to_node), producing 70,274,887 bytes with 0 malformed or comment lines."),
        ("Deterministic 10,000-Node BFS Sample", "Rather than naive head-N line truncation (which breaks graph connectivity), Breadth-First Search from a fixed seed extracted 10,000 connected nodes and all 67,666 induced edges between them."),
        ("Why Induced BFS Sampling Matters", "Preserving induced edges retains realistic degree distributions, cycles, and 1,763 dangling nodes so the 10K NetworkX comparison (Q5) tests true PageRank behavior."),
    ], font_size=12)

    # -------------------------------------------------------------------------
    # SLIDE 4: System Architecture & Execution Environment
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Infrastructure & Integration", "Containerized 9-Service Hadoop, Pig & Hive Stack Sharing HDFS", 4)

    stages = [
        ("1. HDFS Storage", "Hadoop 3.2.1\n2 DataNodes + NameNode\n/bda/p8/raw, output, pig, hive"),
        ("2. Java MapReduce", "YARN + Java 8\nDegreeCountDriver\nPageRankDriver (10 iter)"),
        ("3. Apache Pig", "Pig 0.17.0 (MR mode)\n9 relational operators\nTop-20 & 706 degree bins"),
        ("4. Apache Hive", "Hive 2.3.2 + PostgreSQL\nExternal, Managed, ORC\nPartitioned JOIN + GROUP BY"),
        ("5. Validation & Viz", "Python 3.10\nNetworkX 10K check\n5 Charts + PDF + Dashboard"),
    ]
    x = 0.65
    for idx, (st_title, st_body) in enumerate(stages):
        add_card(s4, x, 1.55, 2.22, 1.95, bg=SOFT_BLUE if idx in (1, 3) else CARD_BG)
        tb = s4.shapes.add_textbox(Inches(x + 0.14), Inches(1.7), Inches(1.94), Inches(1.65))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = st_title
        p.font.name = FONT_MAIN
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = ACCENT
        p.space_after = Pt(6)
        p2 = tf.add_paragraph()
        p2.text = st_body
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(10.5)
        p2.font.color.rgb = SLATE
        x += 2.45

    add_card(s4, 0.65, 3.8, 12.03, 2.95)
    add_bullets(s4, 0.9, 4.0, 11.5, 2.55, "How Components Integrate Without Manual File Conversions", [
        ("HDFS as Single Source of Truth", "Every module reads and writes strictly typed TSV/ORC files under /bda/p8/, documented in docs/INTERFACE_CONTRACTS.md."),
        ("Reproducible Cluster (infrastructure/docker-compose.yml)", "Runs NameNode, DataNode, ResourceManager, NodeManager, HistoryServer, Hive Metastore (PostgreSQL), HiveServer2, and bda-client."),
        ("Cluster Networking Fix (DEC-008)", "Configured yarn.resourcemanager.hostname=resourcemanager, mapreduce_shuffle, and IP-mode DataNode access in hadoop.env so every fresh cluster executes YARN jobs cleanly."),
    ], font_size=12)

    # -------------------------------------------------------------------------
    # SLIDE 5: HDFS Operations & Verification
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Distributed Storage (HDFS)", "Six Directories, Healthy fsck, 2x Replication & 64 MB Block Split Verified", 5)

    add_table(
        s5, 0.65, 1.5, 12.03, 2.1,
        ["HDFS Path", "Purpose", "Size (Bytes)", "Block Size", "Replication", "fsck Status"],
        [
            ["/bda/p8/raw/full/web-Google.txt", "Full cleaned edge list", "70,274,887", "128 MB (default)", "1", "1 block — OK"],
            ["/bda/p8/raw/sample/web-Google-10k.txt", "10,000-node BFS sample", "929,362", "128 MB (default)", "1 -> 2 (setrep -w 2)", "1 block, Live_repl=2 — OK"],
            ["/bda/p8/raw/blocksize_test/web-Google-64m.txt", "Non-default block test", "70,274,887", "64 MB (67,108,864 B)", "1", "2 blocks (64 MB + 3.02 MB) — OK"],
        ],
        col_widths=[3.6, 2.1, 1.3, 1.7, 1.5, 1.83],
        font_size=10
    )

    add_card(s5, 0.65, 3.85, 5.85, 2.9)
    add_bullets(s5, 0.9, 4.05, 5.35, 2.5, "What Was Verified (hdfs/setup_hdfs.sh)", [
        ("Directory Hierarchy", "Created 6 isolated directories (/bda/p8/raw/full, sample, blocksize_test, output, pig, hive)."),
        ("Physical Replication Change", "Uploaded sample with rep=1, ran hdfs dfs -setrep -w 2, and confirmed Live_repl=2 across 2 DataNodes (172.18.0.4 and 172.18.0.11)."),
        ("Non-Default Block Size", "Uploaded with -D dfs.blocksize=67108864; fsck proved the 67.02 MB file split into 2 physical blocks instead of 1."),
    ], font_size=11)

    add_card(s5, 6.75, 3.85, 5.93, 2.9, bg=SOFT_BLUE)
    add_bullets(s5, 7.0, 4.05, 5.43, 2.5, "hdfs fsck Health Summary (46 ms scan)", [
        ("Cluster Health", "Status: HEALTHY across 2 DataNodes and 1 rack."),
        ("Block Integrity", "4 validated blocks (141,479,136 B total); 100.0% minimally replicated."),
        ("Zero Errors", "Missing blocks: 0  |  Corrupt blocks: 0  |  Under-replicated: 0."),
        ("Practical Implication", "Smaller block sizes (64 MB) increase MapReduce split parallelism, whereas 128 MB minimizes NameNode metadata overhead."),
    ], font_size=11)

    # -------------------------------------------------------------------------
    # SLIDE 6: Java MapReduce Job 1 — Degree Count
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Java MapReduce — Job 1", "DegreeCountDriver Cuts Shuffle Volume by up to 92.6% Using a Combiner", 6)

    add_card(s6, 0.65, 1.5, 6.1, 5.25)
    add_bullets(s6, 0.9, 1.72, 5.6, 4.8, "Implementation (DegreeCountDriver.java)", [
        ("DegreeMapper", "Skips '#' comments and malformed lines; for each edge (u, v), emits (u, '0\\t1') and (v, '1\\t0') while incrementing EDGES_TOTAL."),
        ("DegreeCombiner (Map-Side)", "Pre-sums (in, out) tuples per node on the Mapper before network shuffle, drastically reducing intermediate disk & network I/O."),
        ("NodeHashPartitioner", "Routes keys deterministically via (key.hashCode() & Integer.MAX_VALUE) % numPartitions, preventing negative-hash skew."),
        ("DegreeReducer & Counters", "Aggregates final (inDegree, outDegree) per node and records NODES_TOTAL and DANGLING_NODES (outSum == 0)."),
    ], font_size=11.5)

    add_table(
        s6, 7.0, 1.5, 5.68, 2.65,
        ["Metric / Counter", "10K Sample", "Full web-Google"],
        [
            ["Map Input Records (Edges)", "67,666", "5,105,039"],
            ["Map Output Records", "135,332", "11,765,430"],
            ["Combine Output Records", "10,000", "2,431,065"],
            ["Shuffle Reduction", "92.61%", "79.34%"],
            ["Reduce Output (Nodes)", "10,000", "875,713"],
            ["Dangling Nodes (Out = 0)", "1,763", "136,259"],
        ],
        col_widths=[2.78, 1.4, 1.5],
        font_size=10
    )

    add_card(s6, 7.0, 4.35, 5.68, 2.4, bg=SOFT_BLUE)
    add_bullets(s6, 7.22, 4.52, 5.24, 2.05, "Why This Proves Correctness", [
        ("Exact Graph Accounting", "Reduce output records match exact unique node counts (10,000 and 875,713), and DANGLING_NODES matches Hive SQL (136,259) to the exact integer."),
        ("Unit Tested", "Verified in pure-JVM JUnit 5 + Mockito (PageRankAndDegreeTest.java) prior to cluster execution."),
    ], font_size=10.5)

    # -------------------------------------------------------------------------
    # SLIDE 7: Java MapReduce Job 2 — Iterative PageRank
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Java MapReduce — Job 2", "Iterative PageRank (d = 0.85) With Exact Dangling-Mass Redistribution", 7)

    add_card(s7, 0.65, 1.5, 5.85, 5.25)
    add_bullets(s7, 0.9, 1.72, 5.35, 4.8, "Four-Stage Pipeline (PageRankDriver.java)", [
        ("1. Init & Normalize", "Converts edge list into adjacency lists (nodeId \\t 1/N \\t targets), explicitly registering target-only dangling nodes with empty adjacency lists."),
        ("2. IterMapper (10 Iterations)", "Emits graph structure 'G|oldRank|adj' to self and distributes 'R|(rank / outDegree)' to each outgoing neighbor."),
        ("3. IterReducer (Dangling Mass)", "Applies PR(v) = (1 - d)/N + d * (incomingSum + danglingMass/N) with d = 0.85, preserving total probability mass = 1.0."),
        ("4. Scaled 10^9 Counters & Sort", "Tracks L1_DELTA_SCALED and DANGLING_MASS_SCALED in Hadoop long counters (scaled by 10^9), then sorts descending via DescendingDoubleComparator."),
    ], font_size=11.5)

    add_card(s7, 6.75, 1.5, 5.93, 2.2, bg=SOFT_BLUE)
    tb7 = s7.shapes.add_textbox(Inches(7.0), Inches(1.68), Inches(5.43), Inches(1.85))
    tf7 = tb7.text_frame
    tf7.word_wrap = True
    p = tf7.paragraphs[0]
    p.text = "Mathematical Formulation"
    p.font.name = FONT_MAIN
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = NAVY
    p.space_after = Pt(8)
    p2 = tf7.add_paragraph()
    p2.text = "PR_new(v) = (1 - d) / N  +  d * [ SUM(PR(u) / out(u))  +  M_dangling / N ]"
    p2.font.name = FONT_MONO
    p2.font.size = Pt(11)
    p2.font.bold = True
    p2.font.color.rgb = ACCENT
    p2.space_after = Pt(8)
    p3 = tf7.add_paragraph()
    p3.text = "Where d = 0.85, N = 875,713, and M_dangling is the sum of ranks of all 136,259 zero-out-degree pages from the previous iteration."
    p3.font.name = FONT_MAIN
    p3.font.size = Pt(11)
    p3.font.color.rgb = SLATE

    add_card(s7, 6.75, 3.9, 5.93, 2.85)
    add_bullets(s7, 7.0, 4.1, 5.43, 2.45, "Verification & Mass Conservation", [
        ("Total Probability Mass", "Full 875,713-node output sums to 0.999998720 (within floating-point rounding of 1.0)."),
        ("JUnit 5 Automated Tests", "3/3 tests in PageRankAndDegreeTest pass on both Windows JDK and Linux Java 8 inside bda-client."),
        ("Zero-Leak Design", "Without M_dangling/N redistribution, 15.56% of nodes would leak rank every round and diverge from NetworkX."),
    ], font_size=11)

    # -------------------------------------------------------------------------
    # SLIDE 8: Apache Pig Analytics
    # -------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Apache Pig ETL", "Nine Pig Latin Operators & Built-In Functions Process 5.1M Edges", 8)

    add_card(s8, 0.65, 1.5, 6.2, 5.25)
    add_bullets(s8, 0.9, 1.72, 5.7, 4.8, "Operators Implemented (pig/degree_analysis.pig)", [
        ("LOAD & FILTER", "Ingests tab-separated edges and filters null or '#' comment lines."),
        ("DISTINCT", "Performs defensive edge deduplication before degree aggregation."),
        ("GROUP & FOREACH", "Groups by from_node and to_node; uses COUNT() to compute out-degree and in-degree."),
        ("ORDER & LIMIT", "Ranks and extracts Top-20 in-degree (top20_indegree.csv) and Top-20 out-degree (top20_outdegree.csv)."),
        ("JOIN (FULL OUTER) & SPLIT", "Unifies in/out degrees per node and splits dangling (out_degree == 0) vs. active pages."),
        ("LOG10 Built-In", "Computes LOG10(degree + 1) across 706 full degree bins (degree_distribution.csv)."),
    ], font_size=11)

    add_table(
        s8, 7.1, 1.5, 5.58, 3.2,
        ["Rank", "Top Out-Deg Node", "Out-Degree", "Top In-Deg Node", "In-Degree"],
        [
            [f"#{i+1}", top20_out[i]["node_id"], f"{int(top20_out[i]['out_degree']):,}",
             top20_in[i]["node_id"], f"{int(top20_in[i]['in_degree']):,}"]
            for i in range(6)
        ],
        col_widths=[0.65, 1.35, 1.1, 1.35, 1.13],
        font_size=10
    )

    add_card(s8, 7.1, 4.9, 5.58, 1.85, bg=SOFT_BLUE)
    add_bullets(s8, 7.32, 5.05, 5.14, 1.55, "Cross-Verified Pig Output", [
        ("Exact Bin Count", "Matched all 123 sample bins and 706 full degree bins directly against raw edge counts."),
        ("Execution Mode", "Executed in YARN MapReduce mode (-x mapreduce) via run_pig_and_export.sh."),
    ], font_size=10.5)

    # -------------------------------------------------------------------------
    # SLIDE 9: Apache Hive Data Warehouse
    # -------------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Apache Hive Warehouse", "SNAPPY ORC Storage Cuts Footprint by 55.3% & Powers SQL Analytics", 9)

    add_table(
        s9, 0.65, 1.5, 12.03, 2.55,
        ["Hive Table", "Table Type", "Storage Format", "Partitioning", "Role in P8 Pipeline"],
        [
            ["edges_raw_ext", "External", "TEXTFILE", "None", "Schema-on-read over /bda/p8/raw/full (non-destructive)"],
            ["edges_managed", "Managed", "TEXTFILE (67.0 MB)", "None", "Deduplicated clean edges managed by Hive Metastore"],
            ["edges_orc", "Managed", "ORC + SNAPPY (30.0 MB)", "None", "Columnar compressed table (55.31% storage savings)"],
            ["node_degrees_part", "Managed", "ORC", "dataset_scope ('full', 'sample')", "Partitioned degree table enabling partition pruning"],
            ["pagerank_scores_ext", "External", "TEXTFILE", "None", "Reads Java MapReduce final output for Q1 JOIN queries"],
        ],
        col_widths=[2.1, 1.2, 2.35, 2.35, 4.03],
        font_size=10
    )

    add_card(s9, 0.65, 4.3, 5.85, 2.45)
    add_bullets(s9, 0.9, 4.48, 5.35, 2.1, "Relational Queries Executed (Beeline)", [
        ("JOIN + GROUP BY", "FULL OUTER JOIN on edges_orc computes in_degree and out_degree; JOIN with pagerank_scores_ext answers Q1."),
        ("Dangling Aggregation (Q2)", "SUM(CASE WHEN out_degree = 0 THEN 1 ELSE 0 END) returns 136,259 dangling nodes (15.5598%)."),
    ], font_size=11)

    add_card(s9, 6.75, 4.3, 5.93, 2.45, bg=SOFT_BLUE)
    add_bullets(s9, 7.0, 4.48, 5.43, 2.1, "Storage Efficiency Proof (hdfs dfs -du)", [
        ("edges_managed (TEXTFILE)", "70,274,887 bytes (67.0 MB)"),
        ("edges_orc (ORC + SNAPPY)", "31,408,072 bytes (30.0 MB)"),
        ("Net Reduction", "38,866,815 bytes saved (55.31% smaller) with faster columnar scans."),
    ], font_size=11)

    # -------------------------------------------------------------------------
    # SLIDE 10: Question 1 — Top 20 PageRank vs Top 20 In-Degree
    # -------------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Answer to Question 1", "Top-20 PageRank & Top-20 In-Degree Share 15/20 Pages — Authority Beats Volume", 10)

    q1_rows = []
    for i in range(10):
        r = top20_pr[i]
        in_top20 = "Yes" if r["node_id"] in in_set else "PR Only"
        q1_rows.append([
            f"#{i+1}", r["node_id"], f"{float(r['pagerank']):.6e}",
            f"{int(r['in_degree']):,}", f"{int(r['out_degree']):,}", in_top20
        ])
    add_table(
        s10, 0.65, 1.5, 6.5, 4.05,
        ["PR Rank", "Node ID", "PageRank", "In-Degree", "Out-Deg", "Top-20 In?"],
        q1_rows,
        col_widths=[0.8, 1.0, 1.6, 1.1, 0.9, 1.1],
        font_size=9.5
    )

    add_card(s10, 0.65, 5.68, 6.5, 1.15, bg=SOFT_BLUE)
    add_bullets(s10, 0.85, 5.78, 6.1, 0.95, None, [
        ("Key Finding", "Node 537039 has the highest in-degree (6,326) yet ranks #4 in PageRank; Node 597621 (5,354 links) ranks #1 because higher-rank pages link to it. Five nodes (486980, 425770, 908351, 7314, 691633) enter Top-20 PageRank without Top-20 In-Degree."),
    ], font_size=10)

    s10.shapes.add_picture(str(CHARTS / "03_top20_pagerank.png"), Inches(7.3), Inches(1.5), width=Inches(5.38))

    # -------------------------------------------------------------------------
    # SLIDE 11: Question 2 — Dangling Nodes (Zero Outgoing Links)
    # -------------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Answer to Question 2", "136,259 Web Pages (15.56%) Have Zero Outgoing Links", 11)

    add_kpi(s11, 0.65, 1.55, 3.85, 1.5, "Total Graph Nodes", f"{dangling['total_nodes']:,}", "Verified by MapReduce, Pig & Hive")
    add_kpi(s11, 4.74, 1.55, 3.85, 1.5, "Dangling Nodes (Out = 0)", f"{dangling['dangling_nodes']:,}", "Sink pages with no out-links")
    add_kpi(s11, 8.83, 1.55, 3.85, 1.5, "Dangling Percentage", f"{dangling['dangling_pct']:.4f}%", "Nearly 1 in 6 pages in web-Google")

    add_card(s11, 0.65, 3.35, 5.85, 3.35)
    add_bullets(s11, 0.9, 3.55, 5.35, 2.95, "How We Computed & Cross-Checked Q2", [
        ("Apache Hive SQL", "SUM(CASE WHEN out_degree = 0 THEN 1 ELSE 0 END) on node_degrees_part returned 136,259."),
        ("Java MapReduce Counter", "DegreeCountDriver incremented DANGLING_NODES whenever outSum == 0, matching 136,259."),
        ("Apache Pig SPLIT", "SPLIT node_degrees INTO dangling_nodes IF out_degree == 0L confirmed the same count."),
    ], font_size=11.5)

    add_card(s11, 6.75, 3.35, 5.93, 3.35, bg=SOFT_BLUE)
    add_bullets(s11, 7.0, 3.55, 5.43, 2.95, "Why Dangling Nodes Matter Algorithmically", [
        ("Rank Absorption", "A sink page receives PageRank from incoming links but has nowhere to pass it forward."),
        ("Mass Leakage Prevention", "Our PageRankDriver tracks total rank held by all 136,259 dangling nodes (0.07735 at Iter 10) and redistributes it uniformly (+ d * M_dangling / N)."),
        ("Notable Hub Sink", "Node 885605 has 4,847 incoming links and 0 outgoing links, yet still ranks #18 in PageRank."),
    ], font_size=11.5)

    # -------------------------------------------------------------------------
    # SLIDE 12: Question 3 — Degree Distribution (Log-Log)
    # -------------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Answer to Question 3", "Degree Distribution Follows a Heavy-Tailed Power-Law Structure", 12)

    s12.shapes.add_picture(str(CHARTS / "01_degree_distribution_loglog.png"), Inches(0.65), Inches(1.45), width=Inches(7.35))

    add_card(s12, 8.2, 1.45, 4.48, 5.3)
    add_bullets(s12, 8.42, 1.68, 4.04, 4.85, "Distribution Characteristics", [
        ("Power-Law Slope", "On log-log axes, both In-Degree and Out-Degree form a straight downward line—characteristic of scale-free web graphs."),
        ("Long Tail of Low-Degree Pages", f"286,895 pages have In-Degree = 1 and 161,168 pages have In-Degree = 0 across {len(deg_dist)} distinct degree bins."),
        ("Small Set of Mega-Hubs", "Max In-Degree reaches 6,326 (Node 537039), while Max Out-Degree reaches 456 (Node 506742)."),
        ("Data Source", "Computed by Apache Pig (degree_analysis.pig) and cross-verified in Hive."),
    ], font_size=11)

    # -------------------------------------------------------------------------
    # SLIDE 13: Question 4 — PageRank Convergence
    # -------------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "Answer to Question 4", "PageRank Converges Exponentially: L1 Delta Drops 98.7% by Iteration 10", 13)

    s13.shapes.add_picture(str(CHARTS / "02_pagerank_convergence.png"), Inches(0.65), Inches(1.45), width=Inches(6.9))

    sel_iters = [conv_rows[0], conv_rows[1], conv_rows[2], conv_rows[4], conv_rows[7], conv_rows[9]]
    add_table(
        s13, 7.75, 1.45, 4.93, 2.95,
        ["Iter", "L1 Delta", "Dangling Mass", "Time (s)"],
        [[r["iteration"], f"{float(r['l1_delta']):.6f}", f"{float(r['dangling_mass']):.6f}", f"{float(r['duration_sec']):.1f}"] for r in sel_iters],
        col_widths=[0.6, 1.5, 1.6, 1.23],
        font_size=10
    )

    add_card(s13, 7.75, 4.6, 4.93, 2.15, bg=SOFT_BLUE)
    add_bullets(s13, 7.98, 4.78, 4.48, 1.8, "Convergence Insights", [
        ("Rapid Stabilization", "L1 change falls from 0.876854 (Iter 1) to 0.054972 (Iter 5) and 0.011259 (Iter 10)."),
        ("Steady Dangling Mass", "Dangling mass stabilizes smoothly from 0.114895 to 0.077348 by Iteration 10."),
    ], font_size=10.5)

    # -------------------------------------------------------------------------
    # SLIDE 14: Question 5 — 10K NetworkX Validation
    # -------------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "Answer to Question 5", "10K MapReduce PageRank Matches Python NetworkX (Spearman rho = 0.99989)", 14)

    s14.shapes.add_picture(str(CHARTS / "05_networkx_validation.png"), Inches(0.65), Inches(1.45), width=Inches(6.9))

    add_kpi(s14, 7.75, 1.45, 2.38, 1.35, "Spearman Rho", f"{nx_val['spearman_rho']:.5f}", "Rank-order correlation")
    add_kpi(s14, 10.3, 1.45, 2.38, 1.35, "Pearson r", f"{nx_val['pearson_r']:.6f}", "Linear score correlation")
    add_kpi(s14, 7.75, 2.98, 2.38, 1.35, "Top-20 Overlap", f"{nx_val['top20_overlap']} / 20", "100% Top-20 match")
    add_kpi(s14, 10.3, 2.98, 2.38, 1.35, "Total L1 Error", f"{nx_val['l1_error']:.6f}", "Across all 10,000 nodes")

    add_card(s14, 7.75, 4.55, 4.93, 2.2, bg=SOFT_BLUE)
    add_bullets(s14, 7.98, 4.72, 4.48, 1.85, "Why This Proves Correctness", [
        ("Independent Ground Truth", "Compared 10-iteration Hadoop MapReduce against nx.pagerank(G, alpha=0.85, tol=1e-9)."),
        ("Identical Top-20", "All 20 highest-ranked nodes match (e.g., #1 Node 438493: MR 0.01414 vs NX 0.01398)."),
    ], font_size=10.5)

    # -------------------------------------------------------------------------
    # SLIDE 15: Scale Benchmark (10K vs Full)
    # -------------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "Scale Benchmark", "75.4x Larger Graph Completed in Only 1.96x Total Runtime (290s vs. 567s)", 15)

    s15.shapes.add_picture(str(CHARTS / "04_scale_benchmark.png"), Inches(0.65), Inches(1.45), width=Inches(6.6))

    s_10k = scale["sample_10k"]
    s_full = scale["full_web_google"]
    add_table(
        s15, 7.45, 1.45, 5.23, 2.75,
        ["Metric / Stage", "10K Sample", "Full web-Google"],
        [
            ["Edges (Map Input)", f"{s_10k['counters']['edges_total']:,}", f"{s_full['counters']['edges_total']:,}"],
            ["Nodes (Reduce Out)", f"{s_10k['counters']['nodes_total']:,}", f"{s_full['counters']['nodes_total']:,}"],
            ["Dangling Nodes", f"{s_10k['counters']['dangling_nodes']:,}", f"{s_full['counters']['dangling_nodes']:,}"],
            ["Degree Job Time", f"{s_10k['degree_job_sec']} s", f"{s_full['degree_job_sec']} s"],
            ["PageRank (10 Iter)", f"{s_10k['pagerank_10iter_sec']} s", f"{s_full['pagerank_10iter_sec']} s"],
            ["Total Pipeline Time", f"{s_10k['total_sec']} s", f"{s_full['total_sec']} s"],
        ],
        col_widths=[2.13, 1.45, 1.65],
        font_size=10
    )

    add_card(s15, 7.45, 4.4, 5.23, 2.35, bg=SOFT_BLUE)
    add_bullets(s15, 7.68, 4.58, 4.78, 2.0, "Sub-Linear Scaling Analysis", [
        ("Amortized YARN Overhead", "Container launch and JVM startup dominate small jobs (290s for 67K edges)."),
        ("High Throughput at Scale", "Scaling 75.4x in edges (to 5.1M) increased total runtime by only 1.96x (567s)."),
    ], font_size=10.5)

    # -------------------------------------------------------------------------
    # SLIDE 16: Summary, Engineering Verification & Team Contributions
    # -------------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank)
    add_header(s16, "Conclusion", "Verified End-to-End Pipeline & Key Takeaways", 16)

    add_card(s16, 0.65, 1.5, 5.85, 5.2)
    add_bullets(s16, 0.9, 1.72, 5.35, 4.75, "Core Technical Takeaways", [
        ("Quality Over Quantity (Q1)", "15/20 overlap between PageRank and In-Degree confirms link authority outweighs raw link count."),
        ("Dead-End Handling (Q2)", "15.56% (136,259) dangling nodes require uniform rank redistribution to conserve probability mass."),
        ("Scale-Free Topology (Q3)", "Log-log degree distribution exhibits power-law scaling across 706 degree bins."),
        ("Rapid Convergence & Parity (Q4–Q5)", "L1 delta drops 98.7% in 10 iterations and achieves 0.99989 Spearman correlation against NetworkX."),
        ("Storage & Compute Efficiency", "Map-side Combiner cut shuffle by up to 92.6%, and Hive SNAPPY ORC reduced storage by 55.31%."),
    ], font_size=11)

    add_card(s16, 6.75, 1.5, 5.93, 5.2, bg=SOFT_BLUE)
    add_bullets(s16, 7.0, 1.72, 5.43, 4.75, "Team Module Ownership & Verification", [
        ("Member 1 (Tech Lead)", "Docker Compose Hadoop/Pig/Hive stack, Java MapReduce (DegreeCountDriver, PageRankDriver), JUnit 5 tests, repo integration."),
        ("Member 2 (Data Eng)", "SNAP web-Google prep & 10K BFS sample, HDFS fsck/setrep/64 MB tests, Apache Pig (9 operators + LOG10)."),
        ("Member 3 (DW & Validation)", "Apache Hive (External, Managed, Partitioned, ORC, Joins), NetworkX 10K validation, Scale benchmarks."),
        ("Member 4 (Viz & Reporting)", "5 Matplotlib 300-DPI charts, SlatePulse interactive dashboard, and compiled final PDF report."),
        ("Thank You", "Questions and live dashboard demonstration ready."),
    ], font_size=11)

    OUT_PPT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPT)
    print(f"[ppt] Saved {len(prs.slides)}-slide presentation -> {OUT_PPT} ({OUT_PPT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
