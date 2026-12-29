# Tech Field Notes · 기술 데일리 리포트
[일일 목록](https://gyungsublee.github.io/tech-reference-daily/) · [초기 2026-12-29 테스트](https://gyungsublee.github.io/tech-reference-daily/daily/2026-12-29.html)

AI·컴퓨터 기술에 집중하는 한국어 리포트. 6개 트랙, 원문과 보고서 모달, 확인 상태·한계·논문 실험 및 세미나 자료. 초기 테스트 상세는 그대로 보존하며 이후 호는 원문 근거 검증을 강화한다.

- `data/issue-YYYY-MM-DD.json`: 일별 카드 및 상세 보고서, 검증 근거와 소스 수집 상태.
- `render.py YYYY-MM-DD`: 검증된 새 날짜만 렌더링, 목록 갱신.
- `validate.py YYYY-MM-DD`: 구조·출처·필수 필드·이미지 검증. 의미 검증은 편집자가 원문과 대조해야 한다.
- `build_archive.py`: 기존 상세 보존, 일일 목록 재생성.
- `EDITORIAL.md`, `SOURCES.md`: 편집·수집 기준.
- Pages main / root 자동 배포. 일일 수집과 한국어 분석은 별도 예약 작업에서 수행하고, 정적 파일만 저장소에 발행한다. 비밀·토큰·비공개 자료는 이 저장소에 넣지 않는다.

실행: `python3 -m unittest discover -s tests` · `python3 validate.py YYYY-MM-DD` · `python3 render.py YYYY-MM-DD`.
