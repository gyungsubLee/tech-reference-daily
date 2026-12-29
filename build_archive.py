"""Build archive using only published issue HTML and its data; never regenerate past detail."""
from pathlib import Path
import json,html
def build_archive(root):
    rows=[]
    for f in sorted((root/'data').glob('issue-????-??-??.json'), reverse=True):
        data=json.loads(f.read_text())
        d=data['date']
        if not (root/'daily'/f'{d}.html').is_file():continue
        counts={g['id']:len(g['items']) for g in data['groups']}
        total=sum(counts.values()); esc=html.escape(d,quote=True)
        label=' · 초기 테스트본' if d=='2026-12-29' else ''
        rows.append(f'<article class="tech-home-row"><div><time datetime="{esc}">{esc.replace("-",".")}{label}</time><h2>AI·컴퓨터 기술 리포트</h2><p>{total}개 · 필수 이슈/발표 {counts.get("issues",0)+counts.get("official",0)}개 · 논문 {counts.get("papers",0)}편 · 세미나 {counts.get("talks",0)}건</p></div><a class="dfn-control dfn-archive-primary" href="daily/{esc}.html">리포트 보기</a></article>')
    (root/'index.html').write_text('''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tech Field Notes · 일일 리포트</title><link rel="stylesheet" href="assets/tech-ds.css"></head><body class="dfn-ui review"><header class="dfn-shell dfn-mast"><a class="dfn-brand" href="./" aria-label="Tech Field Notes 목록"><span class="dfn-mark">F.N</span><span>Tech<br>Field Notes</span></a><span class="review-badge">DAILY REPORTS</span></header><main class="dfn-shell"><header class="review-intro"><h1>기술 데일리 리포트</h1></header><p class="tech-summary">공식 연구 및 기술 발표, 중요 이슈, 논문·엔지니어링·개발자 커뮤니티·세미나. 각 아이템에 한국어 심층 보고서를 포함합니다. 12월 29일은 초기 테스트본으로 보존합니다.</p><section class="review-section"><header class="review-heading"><h2>일일 목록</h2><span>'''+str(len(rows))+'''개 리포트</span></header>'''+''.join(rows)+'''</section></main></body></html>''',encoding='utf-8')
if __name__=='__main__':build_archive(Path(__file__).resolve().parent)
