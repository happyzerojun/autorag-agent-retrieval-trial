"""results.txt의 순위 목록(ranks)으로 hit@k와 MRR을 다시 계산해 기록값·README 표와 맞는지 확인한다.

모델·코퍼스 없이 돈다. 사용: python3 -I verify_results.py
"""
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def recompute(ranks):
    n = len(ranks)
    hit = {k: sum(1 for r in ranks if r is not None and r <= k) for k in (1, 3, 5)}
    mrr = sum(1 / r for r in ranks if r is not None) / n
    return n, hit, mrr


readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
fail = 0
for line in open(os.path.join(HERE, "results.txt"), encoding="utf-8"):
    if not line.strip():
        continue
    cols = line.rstrip("\n").split("\t")
    mode = cols[0]
    rec = dict(c.split("=", 1) for c in cols[1:] if "=" in c and not c.startswith("ranks"))
    ranks = ast.literal_eval(line.split("ranks=", 1)[1])
    n, hit, mrr = recompute(ranks)
    got = {f"hit@{k}": f"{hit[k]}/{n}" for k in hit}
    got["MRR"] = f"{mrr:.3f}"
    ok = all(rec[key] == val for key, val in got.items())
    row = f"| {got['hit@1']} | {got['hit@3']} | {got['hit@5']} | {got['MRR']} |"
    in_readme = row in readme
    status = "OK" if ok and in_readme else "MISMATCH"
    fail += status != "OK"
    print(f"{status:8} {mode:30} hit@1={got['hit@1']:5} hit@3={got['hit@3']:5} "
          f"hit@5={got['hit@5']:5} MRR={got['MRR']}  README 표 {'일치' if in_readme else '불일치'}")

print("전부 일치" if fail == 0 else f"불일치 {fail}건")
sys.exit(1 if fail else 0)
