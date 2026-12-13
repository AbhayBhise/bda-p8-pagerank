#!/usr/bin/env python3
"""Unit test for validation/networkx_pagerank.py using a synthetic directed graph."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import networkx as nx


class TestNetworkXValidation(unittest.TestCase):
    def test_validation_script_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            edges_file = tmp_path / "edges.txt"
            mr_dir = tmp_path / "mr_out"
            mr_dir.mkdir()
            out_json = tmp_path / "validation.json"

            # Directed graph with a dangling node (4 -> no outgoing) and cycles
            edges = [("0", "1"), ("0", "2"), ("1", "2"), ("2", "0"), ("2", "3"), ("3", "4")]
            edges_file.write_text("\n".join(f"{u}\t{v}" for u, v in edges) + "\n", encoding="utf-8")

            g = nx.DiGraph(edges)
            pr = nx.pagerank(g, alpha=0.85, max_iter=100, tol=1e-9)
            (mr_dir / "part-r-00000").write_text(
                "\n".join(f"{n}\t{score:.10f}" for n, score in pr.items()) + "\n",
                encoding="utf-8",
            )

            script = Path(__file__).resolve().parent / "networkx_pagerank.py"
            res = subprocess.run(
                [sys.executable, str(script), "--edges", str(edges_file), "--mr-output", str(mr_dir), "--out-json", str(out_json)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("[validation]", res.stdout)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["nodes_compared"], 5)
            self.assertEqual(data["edges"], 6)
            self.assertGreaterEqual(data["spearman_rho"], 0.999)
            self.assertGreaterEqual(data["pearson_r"], 0.999)
            self.assertLess(data["l1_error"], 1e-6)
            self.assertEqual(data["top20_overlap"], 5)


if __name__ == "__main__":
    unittest.main()
