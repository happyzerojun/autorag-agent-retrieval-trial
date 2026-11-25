<div align="center">
  <h1>AutoRAG Agent 검색 방식 비교 시험</h1>
  <p><strong>AutoRAG Agent 2.14.2의 로컬 검색(밀집·희소·하이브리드)을 같은 질문 12개로 비교한 기록입니다.</strong></p>
  <p>2026.11.25 · macOS · 모델 없는 검색(lite) 경로 · API 키 미사용</p>
</div>

## 개요

문서를 색인하고 질문 12개로 검색 방식별 적중률을 쟀습니다. 질문과 정답 기준은 직접 만들었습니다.
답변 생성 단계는 이 시험의 범위가 아닙니다.

| 항목 | 내용 |
|---|---|
| 도구 | AutoRAG Agent `@autorag/librarian` 2.14.2, MinSync 0.7.6 |
| 임베딩 | Qwen/Qwen3-Embedding-0.6B (1024차원, 로컬) |
| 희소 검색 | nlpai-lab/KURE-Sparse-nano (로컬) |
| 환경 | macOS, Node v24.21.0 |
| 문서 | M-SPACE AI 비서 설계 문서 12개(마크다운, 약 240KB), 청크 220개 |
| 질문 | 12개, 정답 파일과 핵심어를 질문마다 지정 |

## 결과

| 방식 | hit@1 | hit@3 | hit@5 | MRR | 12문항 소요 |
|---|---|---|---|---|---|
| 밀집(Qwen3 임베딩) | 3/12 | 6/12 | 9/12 | 0.406 | 6.0초 |
| 희소(KURE-Sparse) | 6/12 | 10/12 | 11/12 | 0.660 | 2.4초 |
| 하이브리드(MinSync) | 4/12 | 10/12 | 12/12 | 0.593 | 9.1초 |
| AutoRAG `lite retrieve`(하이브리드, 상위 5) | 4/12 | 10/12 | 11/12 | 0.572 | 23.8초 |

- 5위 안 적중은 하이브리드가 12/12로 가장 높습니다.
- 1위 적중과 MRR은 희소가 가장 높습니다.
- 질문 12개, 문서 12개 규모의 측정입니다.

## Neural Engine 점검 오류와 해결

첫 `autorag refresh`는 13분 1초 걸렸고 문서 12개의 색인이 모두 실패했습니다.

```text
sparse encoder check failed: embedding failed: ANE self-test failed:
splade_64 text 0 has cosine 0.478538 to the reference (minimum 0.995)
```

희소 인코더의 Neural Engine 자체 점검이 이 맥에서 통과하지 못한 것입니다.
작업 폴더의 MinSync 설정 `.minsync/config.toml`의 `[sparse]` 항목에 `device = "cpu"`를 추가했습니다.

```toml
[sparse]
id = "native:nlpai-lab/KURE-Sparse-nano"
device = "cpu"
```

그 뒤 `minsync sync --full`이 성공했습니다. 문서 12개, 청크 220개, 199초, 실패 0건입니다.

## 실행 순서

```bash
npm install @autorag/librarian
export AUTORAG_HOME=./home AUTORAG_CONFIG=./home/config.json AUTORAG_NO_UPDATE_CHECK=1
autorag lite init --search-paths ./corpus --workspace ./workspace
autorag refresh --json                       # 색인. 위 오류가 나면 device = "cpu"를 추가
(cd workspace/.autorag/minsync && ../bin/minsync sync --full --format json)
MINSYNC_DIR=workspace/.autorag/minsync python3 -I eval_minsync.py
python3 -I eval_autorag_lite.py
```

## 파일

| 파일 | 내용 |
|---|---|
| `data/questions.tsv` | 질문 12개, 정답 파일, 핵심어 |
| `data/README.md` | 정답 정의와 적중 기준 |
| `eval_minsync.py` | 밀집·희소·하이브리드 비교 |
| `eval_autorag_lite.py` | `autorag lite retrieve` 평가 |
| `results.txt` | 측정 출력 원본 |
| `RESULT.md` | 실행 기록 |

## 다음 계획

- 생성 단계를 Qwen API로 붙여 답변의 근거 인용 비율을 잽니다.
- 질문 수를 40개로 늘리고 청크 크기를 바꿔 같은 방식으로 비교합니다.
