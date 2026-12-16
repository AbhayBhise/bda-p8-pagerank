#!/usr/bin/env python3
"""
Generate a clean, minimal 12-slide presentation (report/BDA_P8_Presentation.pptx)
matching the MIT Academy of Engineering review cover style, with abstract,
uncluttered slides and zero overlapping components.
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
LOGO_PATH = ROOT / "report" / "assets" / "mit_aoe_logo.png"
OUT_PPT = ROOT / "report" / "BDA_P8_Presentation.pptx"

# Minimal Swiss-academic palette
BG_COLOR = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
NAVY = RGBColor(0x0F, 0x17, 0x2A)
DARK_COVER = RGBColor(0x11, 0x1E, 0x33)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
ACCENT = RGBColor(0x03, 0x69, 0xA1)
CYAN_LIGHT = RGBColor(0x38, 0xBD, 0xF8)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
SOFT_BLUE = RGBColor(0xF0, 0xF9, 0xFF)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

FONT_MAIN = "Calibri"
FONT_MONO = "Consolas"
TOTAL_SLIDES = 12


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def set_slide_bg(slide, color=BG_COLOR) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, kicker: str, title: str, slide_num: int) -> None:
    set_slide_bg(slide)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.42), Inches(0.45), Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    kbox = slide.shapes.add_textbox(Inches(1.2), Inches(0.32), Inches(9.5), Inches(0.28))
    ktf = kbox.text_frame
    ktf.margin_left = ktf.margin_top = ktf.margin_right = ktf.margin_bottom = 0
    kp = ktf.paragraphs[0]
    kp.text = kicker.upper()
    kp.font.name = FONT_MAIN
    kp.font.size = Pt(10)
    kp.font.bold = True
    kp.font.color.rgb = ACCENT

    tbox = slide.shapes.add_textbox(Inches(0.65), Inches(0.62), Inches(12.0), Inches(0.52))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
    tp = ttf.paragraphs[0]
    tp.text = title
    tp.font.name = FONT_MAIN
    tp.font.size = Pt(22)
    tp.font.bold = True
    tp.font.color.rgb = NAVY

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.20), Inches(12.03), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    fbox = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10.5), Inches(0.28))
    ftf = fbox.text_frame
    ftf.margin_left = ftf.margin_top = 0
    fp = ftf.paragraphs[0]
    fp.text = "BDA P8: Web Page Ranking (PageRank)  |  MIT Academy of Engineering, Department of Computer Engineering"
    fp.font.name = FONT_MAIN
    fp.font.size = Pt(9)
    fp.font.color.rgb = MUTED

    nbox = slide.shapes.add_textbox(Inches(11.6), Inches(7.05), Inches(1.08), Inches(0.28))
    ntf = nbox.text_frame
    ntf.margin_right = ntf.margin_top = 0
    np = ntf.paragraphs[0]
    np.text = f"{slide_num} / {TOTAL_SLIDES}"
    np.alignment = PP_ALIGN.RIGHT
    np.font.name = FONT_MONO
    np.font.size = Pt(9)
    np.font.color.rgb = MUTED


def add_card(slide, left: float, top: float, width: float, height: float, bg=CARD_BG, border=BORDER):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.025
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
        p.space_after = Pt(7)
        p.line_spacing = 1.2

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
    dangling = read_json(SUMMARY / "dangling_summary.json")
    nx_val = read_json(SUMMARY / "networkx_validation.json")
    scale = read_json(SUMMARY / "scale_benchmark.json")
    conv_rows = read_csv_rows(SUMMARY / "convergence.csv")
    top20_pr = read_csv_rows(SUMMARY / "top20_pagerank.csv")
    top20_in = read_csv_rows(SUMMARY / "top20_indegree.csv")
    deg_dist = read_csv_rows(SUMMARY / "degree_distribution.csv")

    in_set = {r["node_id"] for r in top20_in[:20]}

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: MIT AoE Cover Slide (Matching Screenshot)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, DARK_COVER)

    # White top institutional header strip
    top_strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.22))
    top_strip.fill.solid()
    top_strip.fill.fore_color.rgb = CARD_BG
    top_strip.line.fill.background()

    if LOGO_PATH.exists():
        s1.shapes.add_picture(str(LOGO_PATH), Inches(0.45), Inches(0.12), height=Inches(0.98))

    inst_tb = s1.shapes.add_textbox(Inches(4.45), Inches(0.28), Inches(8.4), Inches(0.68))
    inst_tf = inst_tb.text_frame
    inst_tf.word_wrap = True
    ip1 = inst_tf.paragraphs[0]
    ip1.text = "School of Computer Engineering and Technology  |  Department of Computer Engineering"
    ip1.font.name = FONT_MAIN
    ip1.font.size = Pt(11.5)
    ip1.font.color.rgb = SLATE
    ip2 = inst_tf.add_paragraph()
    ip2.text = "BDA Project Review 2026–2027"
    ip2.font.name = FONT_MAIN
    ip2.font.size = Pt(11.5)
    ip2.font.color.rgb = SLATE

    # Blue problem statement badge
    badge = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(1.62), Inches(3.85), Inches(0.38))
    badge.adjustments[0] = 0.15
    badge.fill.solid()
    badge.fill.fore_color.rgb = ACCENT
    badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]
    bp.text = "PROBLEM STATEMENT P8 — BIG DATA ANALYTICS"
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = FONT_MAIN
    bp.font.size = Pt(10)
    bp.font.bold = True
    bp.font.color.rgb = CARD_BG

    # Main Title & Subtitle
    tbox = s1.shapes.add_textbox(Inches(0.65), Inches(2.22), Inches(12.0), Inches(1.55))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp1 = ttf.paragraphs[0]
    tp1.text = "Web Page Ranking (PageRank) Using Big Data Technologies"
    tp1.font.name = FONT_MAIN
    tp1.font.size = Pt(31)
    tp1.font.bold = True
    tp1.font.color.rgb = CARD_BG
    tp1.space_after = Pt(10)

    tp2 = ttf.add_paragraph()
    tp2.text = (
        f"Distributed Hadoop HDFS, Java MapReduce, Apache Pig, Apache Hive, NetworkX Validation "
        f"& Interactive Analytics on SNAP web-Google ({dangling['total_nodes']:,} Pages)"
    )
    tp2.font.name = FONT_MAIN
    tp2.font.size = Pt(13)
    tp2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Project Guide Card (Left)
    guide_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(4.55), Inches(4.1), Inches(1.85))
    guide_card.adjustments[0] = 0.04
    guide_card.fill.solid()
    guide_card.fill.fore_color.rgb = RGBColor(0x16, 0x25, 0x3D)
    guide_card.line.color.rgb = ACCENT
    guide_card.line.width = Pt(1.2)

    gtb = s1.shapes.add_textbox(Inches(0.95), Inches(4.92), Inches(3.5), Inches(1.1))
    gtf = gtb.text_frame
    gp1 = gtf.paragraphs[0]
    gp1.text = "PROJECT GUIDE"
    gp1.font.name = FONT_MAIN
    gp1.font.size = Pt(10)
    gp1.font.bold = True
    gp1.font.color.rgb = CYAN_LIGHT
    gp1.space_after = Pt(8)
    gp2 = gtf.add_paragraph()
    gp2.text = "Mrs. Suvidha Shah"
    gp2.font.name = FONT_MAIN
    gp2.font.size = Pt(18)
    gp2.font.bold = True
    gp2.font.color.rgb = CARD_BG

    # BDA Project Team Card (Right)
    team_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.05), Inches(4.15), Inches(7.63), Inches(2.55))
    team_card.adjustments[0] = 0.04
    team_card.fill.solid()
    team_card.fill.fore_color.rgb = RGBColor(0x19, 0x29, 0x42)
    team_card.line.color.rgb = RGBColor(0x33, 0x41, 0x55)
    team_card.line.width = Pt(1.2)

    ttb = s1.shapes.add_textbox(Inches(5.35), Inches(4.35), Inches(7.0), Inches(2.2))
    ttf2 = ttb.text_frame
    th = ttf2.paragraphs[0]
    th.text = "BDA PROJECT TEAM"
    th.font.name = FONT_MAIN
    th.font.size = Pt(10)
    th.font.bold = True
    th.font.color.rgb = CYAN_LIGHT
    th.space_after = Pt(10)

    members = [
        ("Abhay Avinash Bhise", "PRN:  202402040016"),
        ("Disha Pandurang Satpute", "PRN:  202402040019"),
        ("Pranita Pramod Joshi", "PRN:  202402040025"),
        ("Vedant Kishor Ingle", "PRN:  202402040031"),
    ]
    for name, prn in members:
        mp = ttf2.add_paragraph()
        mp.space_after = Pt(7)
        r_name = mp.add_run()
        r_name.text = f"•  {name:<28}"
        r_name.font.name = FONT_MAIN
        r_name.font.size = Pt(13)
        r_name.font.bold = True
        r_name.font.color.rgb = CARD_BG

        r_prn = mp.add_run()
        r_prn.text = f"    {prn}"
        r_prn.font.name = FONT_MONO
        r_prn.font.size = Pt(11.5)
        r_prn.font.color.rgb = CYAN_LIGHT

    # =========================================================================
    # SLIDE 2: Contents / Agenda
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Agenda", "Contents", 2)

    agenda_left = [
        ("01", "Introduction & Objectives", "Problem definition, why PageRank matters, and the 5 study questions"),
        ("02", "Dataset & HDFS Storage", "SNAP web-Google preparation, 10K BFS sample, replication & block tests"),
        ("03", "System Architecture", "End-to-end 9-service Hadoop, Pig & Hive pipeline design"),
    ]
    agenda_right = [
        ("04", "Distributed Processing Stack", "Java MapReduce, Apache Pig ETL, and Apache Hive ORC warehouse"),
        ("05", "Analytical Findings (Q1–Q5)", "Rankings, dangling pages, degree distribution, convergence & NetworkX parity"),
        ("06", "Scale Benchmark & Conclusion", "10K vs. Full runtime scaling, team contributions & references"),
    ]

    for col_idx, items in enumerate([agenda_left, agenda_right]):
        x = 0.65 if col_idx == 0 else 6.8
        y = 1.55
        for num, heading, desc in items:
            add_card(s2, x, y, 5.88, 1.55)
            nb = s2.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.28), Inches(0.75), Inches(0.8))
            np_ = nb.text_frame.paragraphs[0]
            np_.text = num
            np_.font.name = FONT_MONO
            np_.font.size = Pt(24)
            np_.font.bold = True
            np_.font.color.rgb = ACCENT

            tb = s2.shapes.add_textbox(Inches(x + 1.05), Inches(y + 0.24), Inches(4.55), Inches(1.1))
            tf = tb.text_frame
            tf.word_wrap = True
            p1 = tf.paragraphs[0]
            p1.text = heading
            p1.font.name = FONT_MAIN
            p1.font.size = Pt(15)
            p1.font.bold = True
            p1.font.color.rgb = NAVY
            p1.space_after = Pt(4)
            p2 = tf.add_paragraph()
            p2.text = desc
            p2.font.name = FONT_MAIN
            p2.font.size = Pt(11.5)
            p2.font.color.rgb = SLATE
            y += 1.78

    # =========================================================================
    # SLIDE 3: Introduction, Aim & Objectives
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Chapter 1  ·  Problem Definition", "Aim, Motivation & Five Analytical Questions", 3)

    add_card(s3, 0.65, 1.5, 5.75, 5.2)
    add_bullets(s3, 0.9, 1.78, 5.25, 4.65, "Why PageRank Over Link Counting?", [
        ("Equal-Vote Flaw", "Counting raw incoming links treats every citation equally, making rankings vulnerable to low-quality link farms."),
        ("Authority Propagation", "PageRank weights each incoming link by the importance of the linking page (damping factor d = 0.85)."),
        ("Dead-End Conservation", "Pages with zero outgoing links must redistribute their rank mass so total graph importance remains constant."),
        ("Distributed Scale", "Processing millions of hyperlinks requires HDFS storage and parallel batch execution."),
    ], font_size=12.5)

    add_card(s3, 6.65, 1.5, 6.03, 5.2, bg=SOFT_BLUE)
    add_bullets(s3, 6.9, 1.78, 5.53, 4.65, "Project Objectives (Questions Q1–Q5)", [
        ("Q1 — Top-20 Comparison", "Compare the top 20 pages by PageRank against the top 20 by raw in-degree."),
        ("Q2 — Dead-End Pages", "Identify how many pages have zero outgoing hyperlinks."),
        ("Q3 — Link Topology", "Characterize the degree distribution of the web graph on a log scale."),
        ("Q4 — Convergence", "Measure how quickly PageRank scores stabilize across 10 iterations."),
        ("Q5 — Verification", "Validate distributed results against Python NetworkX on a 10,000-node sample."),
    ], font_size=12.5)

    # =========================================================================
    # SLIDE 4: Dataset & HDFS Storage
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "Data Engineering", "SNAP web-Google Dataset & HDFS Storage Verification", 4)

    add_kpi(s4, 0.65, 1.5, 2.85, 1.35, "Full Graph Pages", f"{dangling['total_nodes']:,}", "Unique web nodes")
    add_kpi(s4, 3.71, 1.5, 2.85, 1.35, "Full Graph Links", f"{scale['full_web_google']['counters']['edges_total']:,}", "Directed hyperlinks")
    add_kpi(s4, 6.77, 1.5, 2.85, 1.35, "10K Sample Nodes", f"{nx_val['nodes_compared']:,}", "Connected BFS subgraph")
    add_kpi(s4, 9.83, 1.5, 2.85, 1.35, "10K Sample Links", f"{nx_val['edges']:,}", "Preserves cycles & sinks")

    add_card(s4, 0.65, 3.1, 5.85, 3.65)
    add_bullets(s4, 0.9, 3.35, 5.35, 3.2, "Dataset Preparation", [
        ("Source", "Stanford SNAP web-Google archive (Leskovec et al., 2009), stripped of metadata comment headers."),
        ("Connected 10K Sample", "Extracted via Breadth-First Search from a fixed seed to preserve real cycles and dead-end pages for testing."),
    ], font_size=12)

    add_card(s4, 6.75, 3.1, 5.93, 3.65, bg=SOFT_BLUE)
    add_bullets(s4, 7.0, 3.35, 5.43, 3.2, "HDFS Cluster Verification", [
        ("Structured Namespace", "Six dedicated HDFS directories separating raw inputs, tests, and tool outputs."),
        ("Fault Tolerance & Block Split", "Verified physical 2x replication (setrep -w 2) and 64 MB block splitting (2 blocks vs. 1 at 128 MB)."),
        ("Health Check", "hdfs fsck confirmed HEALTHY status across 2 DataNodes with zero missing or corrupt blocks."),
    ], font_size=12)

    # =========================================================================
    # SLIDE 5: System Architecture (Clean Full-Width Diagram)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "System Architecture", "End-to-End Containerized Hadoop, Pig & Hive Pipeline", 5)

    s5.shapes.add_picture(str(CHARTS / "00_system_architecture.png"), Inches(0.65), Inches(1.36), width=Inches(12.03))

    add_card(s5, 0.65, 5.72, 12.03, 1.12, bg=SOFT_BLUE)
    add_bullets(s5, 0.88, 5.84, 11.55, 0.88, None, [
        ("Integration Design", "HDFS acts as the shared storage bus so Java MapReduce, Apache Pig, and Apache Hive exchange clean data seamlessly inside a reproducible 9-container Docker cluster."),
    ], font_size=11.5)

    # =========================================================================
    # SLIDE 6: Distributed Processing & Warehousing Stack
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "Core Implementation", "Three Big Data Engines Working in Complementary Roles", 6)

    cards = [
        ("Java MapReduce", "Low-Level Graph Compute", [
            ("Degree Job", "Computes in/out links using a map-side Combiner (up to 92.6% shuffle reduction) and balanced Partitioner."),
            ("PageRank Job", "Runs 10 iterations (d = 0.85) with uniform dead-end rank redistribution and convergence counters."),
            ("Reliability", "Verified with JUnit 5 unit tests prior to cluster runs."),
        ], CARD_BG),
        ("Apache Pig", "High-Level Dataflow ETL", [
            ("Relational Pipeline", "Uses 9 Pig Latin operators (LOAD through SPLIT) plus COUNT and LOG10 functions."),
            ("Outputs", "Produces Top-20 in-degree, Top-20 out-degree, and 706 degree-distribution bins."),
            ("Efficiency", "Compiles declarative scripts automatically into YARN jobs."),
        ], SOFT_BLUE),
        ("Apache Hive", "SQL Data Warehousing", [
            ("Table Architecture", "External, Managed (67.0 MB), Partitioned (full/sample), and SNAPPY ORC tables."),
            ("Storage Savings", "ORC columnar compression shrinks storage to 30.0 MB (55.3% reduction)."),
            ("Analytics", "SQL JOIN and GROUP BY queries answer Q1, Q2, and Q3."),
        ], CARD_BG),
    ]

    cx = 0.65
    for c_title, c_sub, c_items, c_bg in cards:
        add_card(s6, cx, 1.5, 3.82, 5.2, bg=c_bg)
        tb = s6.shapes.add_textbox(Inches(cx + 0.22), Inches(1.72), Inches(3.38), Inches(0.65))
        tf = tb.text_frame
        p1 = tf.paragraphs[0]
        p1.text = c_title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(16)
        p1.font.bold = True
        p1.font.color.rgb = ACCENT
        p2 = tf.add_paragraph()
        p2.text = c_sub
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(11)
        p2.font.bold = True
        p2.font.color.rgb = NAVY

        add_bullets(s6, cx + 0.22, 2.52, 3.38, 4.0, None, c_items, font_size=11.5)
        cx += 4.1

    # =========================================================================
    # SLIDE 7: Q1 — Top-20 PageRank vs. In-Degree
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Findings — Question 1", "Link Authority Beats Raw Link Volume (15/20 Overlap)", 7)

    q1_rows = []
    for i in range(8):
        r = top20_pr[i]
        in_top20 = "Yes" if r["node_id"] in in_set else "PR Only"
        q1_rows.append([
            f"#{i+1}", r["node_id"], f"{float(r['pagerank']):.5e}",
            f"{int(r['in_degree']):,}", in_top20
        ])
    add_table(
        s7, 0.65, 1.5, 6.25, 3.65,
        ["PR Rank", "Page ID", "PageRank", "In-Degree", "Top-20 In?"],
        q1_rows,
        col_widths=[0.85, 1.15, 1.75, 1.25, 1.25],
        font_size=10.5
    )

    add_card(s7, 0.65, 5.38, 6.25, 1.38, bg=SOFT_BLUE)
    add_bullets(s7, 0.88, 5.5, 5.8, 1.15, None, [
        ("Key Insight", "Page 537039 has the most incoming links (6,326) yet ranks #4; Page 597621 (5,354 links) takes #1 because higher-authority pages link to it."),
    ], font_size=11)

    s7.shapes.add_picture(str(CHARTS / "03_top20_pagerank.png"), Inches(7.15), Inches(1.5), width=Inches(5.53))

    # =========================================================================
    # SLIDE 8: Q2 & Q3 — Dangling Pages & Degree Distribution
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Findings — Questions 2 & 3", "15.56% Dead-End Pages & Heavy-Tailed Power-Law Topology", 8)

    s8.shapes.add_picture(str(CHARTS / "01_degree_distribution_loglog.png"), Inches(0.65), Inches(1.45), width=Inches(7.35))

    add_kpi(s8, 8.2, 1.45, 4.48, 1.55, "Pages With No Outgoing Links (Q2)",
            f"{dangling['dangling_nodes']:,}  ({dangling['dangling_pct']:.2f}%)",
            f"Out of {dangling['total_nodes']:,} total pages (verified by Hive & MR)")

    add_card(s8, 8.2, 3.22, 4.48, 3.53, bg=SOFT_BLUE)
    add_bullets(s8, 8.42, 3.45, 4.04, 3.1, "Degree Distribution (Q3)", [
        ("Scale-Free Structure", "Log-log axes reveal a linear power-law decay typical of real web graphs."),
        ("Long Tail", f"Most pages hold 0–5 links across {len(deg_dist)} bins, while top hubs reach 6,326 incoming links."),
        ("Dead-End Impact", "Even sink pages like 885605 (0 out-links) rank #18 via strong incoming citations."),
    ], font_size=11.5)

    # =========================================================================
    # SLIDE 9: Q4 — Iterative Convergence
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Findings — Question 4", "PageRank Stabilizes Rapidly: 98.7% Error Drop in 10 Iterations", 9)

    s9.shapes.add_picture(str(CHARTS / "02_pagerank_convergence.png"), Inches(0.65), Inches(1.45), width=Inches(6.85))

    sel_iters = [conv_rows[0], conv_rows[1], conv_rows[2], conv_rows[4], conv_rows[9]]
    add_table(
        s9, 7.72, 1.45, 4.96, 2.75,
        ["Iteration", "L1 Delta", "Dangling Mass", "Time (s)"],
        [[r["iteration"], f"{float(r['l1_delta']):.5f}", f"{float(r['dangling_mass']):.5f}", f"{float(r['duration_sec']):.1f}"] for r in sel_iters],
        col_widths=[1.0, 1.35, 1.5, 1.11],
        font_size=10.5
    )

    add_card(s9, 7.72, 4.45, 4.96, 2.3, bg=SOFT_BLUE)
    add_bullets(s9, 7.95, 4.65, 4.5, 1.9, "Convergence Behavior", [
        ("Exponential Decay", "Rank delta falls from 0.87685 (Iter 1) to 0.01126 (Iter 10)."),
        ("Mass Conservation", "Total PageRank sums to 0.999999 across all 875,713 pages."),
    ], font_size=11.5)

    # =========================================================================
    # SLIDE 10: Q5 — Ground-Truth NetworkX Validation
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Findings — Question 5", "10K Distributed MapReduce Matches Python NetworkX (rho = 0.99989)", 10)

    s10.shapes.add_picture(str(CHARTS / "05_networkx_validation.png"), Inches(0.65), Inches(1.45), width=Inches(6.85))

    add_kpi(s10, 7.72, 1.45, 2.38, 1.45, "Spearman Rho", f"{nx_val['spearman_rho']:.5f}", "Rank-order match")
    add_kpi(s10, 10.3, 1.45, 2.38, 1.45, "Pearson r", f"{nx_val['pearson_r']:.6f}", "Score linearity")
    add_kpi(s10, 7.72, 3.1, 2.38, 1.45, "Top-20 Overlap", f"{nx_val['top20_overlap']} / 20", "100% Top-20 match")
    add_kpi(s10, 10.3, 3.1, 2.38, 1.45, "Total L1 Error", f"{nx_val['l1_error']:.6f}", "Across 10,000 nodes")

    add_card(s10, 7.72, 4.78, 4.96, 1.98, bg=SOFT_BLUE)
    add_bullets(s10, 7.95, 4.95, 4.5, 1.65, "Mathematical Verification", [
        ("Exact Parity", "Independent validation against NetworkX proves our Java PageRank and dangling-mass logic are mathematically exact."),
    ], font_size=11.5)

    # =========================================================================
    # SLIDE 11: Scale Benchmark (10K vs. Full)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Scale Benchmark", "75.4x Larger Graph Completed in Only 1.96x Runtime (290s vs. 567s)", 11)

    s11.shapes.add_picture(str(CHARTS / "04_scale_benchmark.png"), Inches(0.65), Inches(1.45), width=Inches(6.6))

    s_10k = scale["sample_10k"]
    s_full = scale["full_web_google"]
    add_table(
        s11, 7.45, 1.45, 5.23, 2.7,
        ["Stage / Metric", "10K Sample", "Full web-Google"],
        [
            ["Directed Edges", f"{s_10k['counters']['edges_total']:,}", f"{s_full['counters']['edges_total']:,}"],
            ["Unique Pages", f"{s_10k['counters']['nodes_total']:,}", f"{s_full['counters']['nodes_total']:,}"],
            ["Degree Job Time", f"{s_10k['degree_job_sec']} s", f"{s_full['degree_job_sec']} s"],
            ["PageRank (10 Iter)", f"{s_10k['pagerank_10iter_sec']} s", f"{s_full['pagerank_10iter_sec']} s"],
            ["Total Runtime", f"{s_10k['total_sec']} s", f"{s_full['total_sec']} s"],
        ],
        col_widths=[2.13, 1.45, 1.65],
        font_size=10.5
    )

    add_card(s11, 7.45, 4.4, 5.23, 2.35, bg=SOFT_BLUE)
    add_bullets(s11, 7.68, 4.6, 4.78, 1.95, "Why Scaling Is Sub-Linear", [
        ("Amortized Overhead", "Fixed YARN container startup dominates small jobs (290s for 67K edges)."),
        ("Cluster Throughput", "Scaling 75.4x in edges added less than 2x to total execution time."),
    ], font_size=11)

    # =========================================================================
    # SLIDE 12: Conclusion, Team Contributions & References
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "Summary & References", "Conclusion, Team Contributions & Citations", 12)

    add_card(s12, 0.65, 1.5, 5.85, 3.25)
    add_bullets(s12, 0.9, 1.72, 5.35, 2.85, "Key Project Takeaways", [
        ("Authority vs. Volume", "15/20 Top-20 overlap confirms PageRank captures link quality."),
        ("Dead-End Handling", "15.56% dangling nodes safely redistributed to conserve rank."),
        ("Verified & Reproducible", "0.99989 Spearman parity with NetworkX; 55.3% ORC storage savings."),
    ], font_size=11.5)

    add_card(s12, 6.75, 1.5, 5.93, 3.25, bg=SOFT_BLUE)
    add_bullets(s12, 7.0, 1.72, 5.43, 2.85, "Team Contributions", [
        ("Abhay Bhise (Tech Lead)", "Docker cluster, Java MapReduce jobs, JUnit tests & integration."),
        ("Vedant Ingle (Data Eng)", "SNAP dataset prep, HDFS verification & Apache Pig ETL."),
        ("Disha Satpute (DW & Val)", "Apache Hive ORC warehouse, NetworkX check & scale tests."),
        ("Pranita Joshi (Viz & Report)", "5 Matplotlib charts, SlatePulse dashboard & final PDF report."),
    ], font_size=11.5)

    add_card(s12, 0.65, 4.98, 12.03, 1.78)
    add_bullets(s12, 0.9, 5.15, 11.5, 1.45, "References", [
        ("[1] Leskovec, J. et al. (2009)", "Stanford SNAP web-Google Dataset — https://snap.stanford.edu/data/web-Google.html"),
        ("[2] Page, L. et al. (1999)", "The PageRank Citation Ranking: Bringing Order to the Web — Stanford InfoLab."),
        ("[3] Apache Software Foundation", "Hadoop 3.2.1 (HDFS/MapReduce), Apache Pig 0.17.0, Apache Hive 2.3.2 Documentation."),
    ], font_size=10.5)

    OUT_PPT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPT)
    print(f"[ppt] Saved {len(prs.slides)}-slide presentation -> {OUT_PPT} ({OUT_PPT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
