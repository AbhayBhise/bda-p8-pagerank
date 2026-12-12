#!/usr/bin/env python3
"""
Download SNAP web-Google.txt.gz, strip '#' comment lines, and generate a deterministic
10,000-node induced BFS subgraph sample for fast iteration, scale testing, and NetworkX validation.
"""

import argparse
import gzip
import os
import urllib.request
from collections import defaultdict, deque
from pathlib import Path

WEB_GOOGLE_URL = "https://snap.stanford.edu/data/web-Google.txt.gz"


def download_dataset(url: str, dest_gz: Path) -> None:
    dest_gz.parent.mkdir(parents=True, exist_ok=True)
    if dest_gz.exists():
        print(f"[skip] Already downloaded: {dest_gz}")
        return
    print(f"[download] Fetching {url} -> {dest_gz} ...")
    urllib.request.urlretrieve(url, dest_gz)
    print(f"[done] Downloaded {dest_gz.stat().st_size / (1024 * 1024):.2f} MB")


def strip_comments(src_gz: Path, dest_txt: Path) -> tuple[int, int]:
    dest_txt.parent.mkdir(parents=True, exist_ok=True)
    edge_count = 0
    nodes: set[str] = set()
    with gzip.open(src_gz, "rt", encoding="utf-8") as fin, open(
        dest_txt, "w", encoding="utf-8", newline="\n"
    ) as fout:
        for line in fin:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) < 2:
                continue
            u, v = parts[0], parts[1]
            fout.write(f"{u}\t{v}\n")
            nodes.add(u)
            nodes.add(v)
            edge_count += 1
    print(f"[clean] Wrote {edge_count:,} edges and {len(nodes):,} nodes -> {dest_txt}")
    return len(nodes), edge_count


def build_bfs_sample(
    full_txt: Path, sample_txt: Path, target_nodes: int = 10_000, seed_node: str = "0"
) -> None:
    sample_txt.parent.mkdir(parents=True, exist_ok=True)
    out_adj: dict[str, list[str]] = defaultdict(list)
    undirected_adj: dict[str, list[str]] = defaultdict(list)
    first_node = None

    with open(full_txt, "r", encoding="utf-8") as fin:
        for line in fin:
            u, v = line.rstrip("\r\n").split("\t")
            if first_node is None:
                first_node = u
            out_adj[u].append(v)
            undirected_adj[u].append(v)
            undirected_adj[v].append(u)

    if first_node is None:
        raise RuntimeError(f"Input graph is empty: {full_txt}")

    start = seed_node if seed_node in undirected_adj else first_node
    visited: set[str] = {start}
    queue = deque([start])

    # Primary deterministic directed BFS from seed_node
    while queue and len(visited) < target_nodes:
        curr = queue.popleft()
        for nxt in out_adj.get(curr, ()):
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
                if len(visited) >= target_nodes:
                    break

    # Deterministic fallback via undirected BFS if directed out-component < target_nodes
    if len(visited) < target_nodes:
        u_queue = deque(sorted(visited))
        while u_queue and len(visited) < target_nodes:
            curr = u_queue.popleft()
            for nxt in undirected_adj.get(curr, ()):
                if nxt not in visited:
                    visited.add(nxt)
                    u_queue.append(nxt)
                    if len(visited) >= target_nodes:
                        break

    # Write induced subgraph edges (both endpoints in visited)
    sample_edges = 0
    with open(full_txt, "r", encoding="utf-8") as fin, open(
        sample_txt, "w", encoding="utf-8", newline="\n"
    ) as fout:
        for line in fin:
            u, v = line.rstrip("\r\n").split("\t")
            if u in visited and v in visited:
                fout.write(f"{u}\t{v}\n")
                sample_edges += 1

    print(
        f"[sample] Wrote {sample_edges:,} induced edges across {len(visited):,} nodes -> {sample_txt}"
    )


def verify_dataset(dataset_path: Path, expected_nodes: int | None = None) -> tuple[int, int]:
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset file missing: {dataset_path}")

    line_count = 0
    comment_lines = 0
    nodes: set[str] = set()

    with open(dataset_path, "r", encoding="utf-8") as fin:
        for line_num, raw in enumerate(fin, start=1):
            s = raw.rstrip("\r\n")
            if s.lstrip().startswith("#") or "#" in s:
                comment_lines += 1
                continue
            parts = s.split("\t")
            if len(parts) != 2 or not parts[0] or not parts[1]:
                raise ValueError(
                    f"Malformed edge at {dataset_path}:{line_num}: {raw!r}"
                )
            nodes.add(parts[0])
            nodes.add(parts[1])
            line_count += 1

    if comment_lines > 0:
        raise AssertionError(
            f"Found {comment_lines} '#' comment lines in {dataset_path}"
        )
    if line_count == 0:
        raise AssertionError(f"Dataset has 0 edges: {dataset_path}")
    if expected_nodes is not None and len(nodes) != expected_nodes:
        raise AssertionError(
            f"Expected {expected_nodes} unique nodes in {dataset_path}, found {len(nodes)}"
        )

    print(
        f"[verify] {dataset_path}: {line_count:,} lines/edges, "
        f"{len(nodes):,} unique nodes, {comment_lines} '#' lines (OK)"
    )
    return line_count, len(nodes)


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare web-Google full and 10K sample datasets.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent, help="Data directory root")
    parser.add_argument("--sample-nodes", type=int, default=10_000, help="Target nodes for BFS sample")
    args = parser.parse_args()

    raw_gz = args.root / "raw" / "web-Google.txt.gz"
    clean_txt = args.root / "processed" / "web-Google.txt"
    sample_txt = args.root / "sample" / "web-Google-10k.txt"

    download_dataset(WEB_GOOGLE_URL, raw_gz)
    if not clean_txt.exists():
        strip_comments(raw_gz, clean_txt)
    else:
        print(f"[skip] Clean full dataset exists: {clean_txt}")

    verify_dataset(clean_txt)
    build_bfs_sample(clean_txt, sample_txt, target_nodes=args.sample_nodes)
    verify_dataset(sample_txt, expected_nodes=args.sample_nodes)


if __name__ == "__main__":
    main()
