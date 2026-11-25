# 실행 기록 (2026-11-25)

## 환경
- macOS, Node v24.21.0
- 설치: `npm install @autorag/librarian` (2.14.2), 약 2분
- 임베딩 Qwen/Qwen3-Embedding-0.6B(1024차원), 희소 검색 nlpai-lab/KURE-Sparse-nano, 모두 로컬
- 채팅 모델과 API 키는 쓰지 않았습니다.
- 설정 폴더는 `AUTORAG_HOME`으로 분리했습니다.
- 참고: Marker-Inc-Korea/AutoRAG의 main은 AutoRAG Agent(npm)이고, 예전 파이썬 AutoRAG는 `legacy/`에 있습니다. 이번에는 AutoRAG Agent만 사용했습니다.

## 데이터와 질문
- 문서: M-SPACE AI 비서 설계 문서 12개(마크다운, 약 240KB)
- 질문 12개, 질문마다 정답 파일 1개와 핵심어 1개
- 적중 기준: 검색된 청크가 정답 파일의 것이고 핵심어를 포함하면 적중

## 순서
1. `autorag lite init --search-paths corpus --workspace workspace`: 성공
2. `autorag refresh --json`: 13분 1초. MinSync 바이너리와 임베딩 모델 내려받기(약 1.8GB)가 대부분이었고, 색인은 12개 파일 모두 실패했습니다.
   - 오류: `sparse encoder check failed: embedding failed: ANE self-test failed: splade_64 text 0 has cosine 0.478538 to the reference (minimum 0.995)`
   - 이 상태의 `autorag lite retrieve`는 결과 0건(`never synced`)입니다.
3. 조치: MinSync 설정 `[sparse]`에 `device = "cpu"` 추가
4. `minsync sync --full`(MinSync 0.7.6): 성공. 파일 12개, 청크 220개, 임베딩 220건, 희소 인코딩 220건, 199초, 실패 0건
5. 검색 방식별 평가

## 결과

| 방식 | hit@1 | hit@3 | hit@5 | MRR | 12문항 소요 |
|---|---|---|---|---|---|
| 밀집(Qwen3 임베딩) | 3/12 | 6/12 | 9/12 | 0.406 | 6.0초 |
| 희소(KURE-Sparse) | 6/12 | 10/12 | 11/12 | 0.660 | 2.4초 |
| 하이브리드(MinSync) | 4/12 | 10/12 | 12/12 | 0.593 | 9.1초 |
| AutoRAG `lite retrieve`(하이브리드, 상위 5) | 4/12 | 10/12 | 11/12 | 0.572 | 23.8초 |

질문별 순위는 `results.txt`에 있습니다(None은 상위 5개 안에 정답 없음).

## 범위
- 모델 없는 검색 경로(lite)만 실행했습니다. 생성 지표는 측정 대상이 아닙니다.
- 파이썬 legacy AutoRAG는 실행하지 않았습니다.
- 질문 12개, 문서 12개 규모입니다.
