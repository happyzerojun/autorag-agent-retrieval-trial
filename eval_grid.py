"""청크 크기(512, 1024, 4096) x top-k(3, 5, 10) x 방식(hybrid, sparse) 평가와 입력 토큰 계산.

사용: TRIAL_DIR=<작업 폴더> python3 eval_grid.py  (tokenizers 필요, 변형 색인은 TRIAL_DIR/variants/c512, c1024)
"""
import json, subprocess, sys, os, time
from tokenizers import Tokenizer
H = os.environ.get("TRIAL_DIR", ".")
TOK = Tokenizer.from_file([os.path.join(r, f) for r, _, fs in os.walk(os.path.expanduser('~/.cache/im-not-llm/models/models--Qwen--Qwen3-Embedding-0.6B')) for f in fs if f == 'tokenizer.json'][0])
BIN = H + '/workspace/.autorag/bin/minsync'
Q = [l.rstrip('\n').split('\t') for l in open(H + '/data/questions.tsv', encoding='utf-8') if l.strip()]
SIZES = {'512': H + '/variants/c512', '1024': H + '/variants/c1024', '4096': H + '/workspace/.autorag/minsync'}
ntok = lambda s: len(TOK.encode(s).ids)
print('size\tmode\ttopk\thit@k\tMRR@k\tavg_input_tokens(question+chunks)\tavg_chunk_tokens')
for size, d in SIZES.items():
    for mode in ['hybrid', 'sparse']:
        per = []
        for q, f, kw in Q:
            r = subprocess.run([BIN, 'query', q, '-k', '10', '--mode', mode, '--format', 'json'], cwd=d, capture_output=True, text=True)
            try: res = json.loads(r.stdout)
            except Exception: res = []
            rank = next((i for i, x in enumerate(res, 1) if x['path'].endswith('/' + f + '.md') and kw in x['text']), None)
            per.append((q, rank, [ntok(x['text']) for x in res]))
        for k in (3, 5, 10):
            hits = sum(1 for _, rk, _ in per if rk and rk <= k)
            mrr = sum(1 / rk for _, rk, _ in per if rk and rk <= k) / len(per)
            inp = sum(ntok(q) + sum(t[:k]) for q, _, t in per) / len(per)
            ch = sum(sum(t[:k]) / max(1, len(t[:k])) for _, _, t in per) / len(per)
            print(f'{size}\t{mode}\t{k}\t{hits}/{len(per)}\t{mrr:.3f}\t{inp:.0f}\t{ch:.0f}')
