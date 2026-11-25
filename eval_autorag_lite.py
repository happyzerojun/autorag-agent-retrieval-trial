"""AutoRAG Agent의 `autorag lite retrieve`(하이브리드)를 같은 질문 세트로 평가한다.

사용: AUTORAG_HOME=<홈> python3 -I eval_autorag_lite.py   (autorag가 PATH에 있어야 한다)
"""
import json
import os
import subprocess
import time

QUESTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "questions.tsv")
questions = [l.rstrip("\n").split("\t") for l in open(QUESTIONS, encoding="utf-8") if l.strip()]

start = time.time()
ranks = []
for question, gold_file, keyword in questions:
    proc = subprocess.run(
        ["autorag", "lite", "retrieve", question, "--top-k", "5", "--json"],
        capture_output=True, text=True,
    )
    try:
        results = json.loads(proc.stdout)["results"]
    except (json.JSONDecodeError, KeyError):
        results = []
    rank = None
    for i, item in enumerate(results, 1):
        if item["source"].endswith("/" + gold_file) and keyword in item["content"]:
            rank = i
            break
    ranks.append(rank)

n = len(ranks)
hit = lambda k: sum(1 for r in ranks if r and r <= k)
mrr = sum(1 / r for r in ranks if r) / n
print(f"autorag-lite-retrieve(hybrid)\thit@1={hit(1)}/{n}\thit@3={hit(3)}/{n}\thit@5={hit(5)}/{n}\tMRR={mrr:.3f}\t{time.time() - start:.1f}s\tranks={ranks}")
