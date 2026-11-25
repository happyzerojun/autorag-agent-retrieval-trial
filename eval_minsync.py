"""MinSync 검색 방식(vector, sparse, hybrid)을 같은 질문 세트로 비교한다.

사용: MINSYNC_DIR=<workspace>/.autorag/minsync python3 -I eval_minsync.py
"""
import json
import os
import subprocess
import time

MINSYNC_DIR = os.environ["MINSYNC_DIR"]
MINSYNC_BIN = os.environ.get("MINSYNC_BIN", os.path.join(MINSYNC_DIR, "..", "bin", "minsync"))
QUESTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "questions.tsv")
TOP_K = 5

questions = [l.rstrip("\n").split("\t") for l in open(QUESTIONS, encoding="utf-8") if l.strip()]


def run(mode):
    ranks = []
    start = time.time()
    for question, gold_file, keyword in questions:
        proc = subprocess.run(
            [MINSYNC_BIN, "query", question, "-k", str(TOP_K), "--mode", mode, "--format", "json"],
            cwd=MINSYNC_DIR, capture_output=True, text=True,
        )
        try:
            results = json.loads(proc.stdout)
        except json.JSONDecodeError:
            results = []
        rank = None
        for i, item in enumerate(results, 1):
            if item["path"].endswith("/" + gold_file + ".md") and keyword in item["text"]:
                rank = i
                break
        ranks.append(rank)
    return ranks, time.time() - start


for mode in ["vector", "sparse", "hybrid"]:
    ranks, seconds = run(mode)
    n = len(ranks)
    hit = lambda k: sum(1 for r in ranks if r and r <= k)
    mrr = sum(1 / r for r in ranks if r) / n
    print(f"{mode}\thit@1={hit(1)}/{n}\thit@3={hit(3)}/{n}\thit@5={hit(5)}/{n}\tMRR={mrr:.3f}\t{seconds:.1f}s\tranks={ranks}")
