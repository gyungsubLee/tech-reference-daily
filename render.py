#!/usr/bin/env python3
"""Render a verified Tech Field Notes issue; preserve the initial static test issue."""
import json,html,pathlib,sys
root=pathlib.Path(__file__).resolve().parent
from datetime import date
if len(sys.argv)!=2: raise SystemExit('Usage: python3 render.py YYYY-MM-DD')
requested=date.fromisoformat(sys.argv[1]).isoformat()
if requested=='2026-12-29': raise SystemExit('Initial test issue is intentionally frozen; use build_archive.py')
from validate import validate_issue
data=json.loads((root/'data'/('issue-'+requested+'.json')).read_text())
validate_issue(data,root)
assert data['date']==requested
groups=data['groups'];reports=data['reports'];day=data['date'];n=sum(len(g['items']) for g in groups);required=sum(len(g['items']) for g in groups if g['id'] in ['issues','official'])
e=lambda v:html.escape(str(v),quote=True)
def link(lbl,href,cls='review-action'):
 return f'<a class="{cls}" href="{e(href)}" target="_blank" rel="noopener noreferrer">{e(lbl)} ↗</a>'
def links(arr):return ''.join(link(a,b) for a,b in arr)
def sec(title,body):return f'<section class="report-section"><h3>{e(title)}</h3>{body}</section>'
def p(s,cls=''):return f'<p class="{cls}">{e(s)}</p>'
def ul(items):return '<ul class="report-ul">'+''.join('<li>'+e(x)+'</li>' for x in items)+'</ul>'
def head(title):
 return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><link rel="stylesheet" href="../assets/tech-ds.css"></head>'
brand='<a class="dfn-brand" href="../" aria-label="Tech Field Notes 목록"><span class="dfn-mark">F.N</span><span>Tech<br>Field Notes</span></a>'
sections=[];templates=[];cid=0
for g in groups:
 cards=[]
 for a in g['items']:
  old,typ,date,metric,desc,ap,arr=a
  r=reports[old];cid+=1;id='case-'+str(cid);paper=g['id']=='papers';seminar=r.get('seminar',False)
  label='논문 전문 분석' if paper else ('세미나 분석' if seminar else '한국어 기술 보고서')
  priority=' dfn-award-tag' if g['id'] in ['issues','official'] else ''
  tag='필수 · 이슈' if g['id']=='issues' else ('필수 · 발표' if g['id']=='official' else typ)
  # Link buttons left; explicit on-card report button right. Click cover/title retains same detailed modal behavior.
  cards.append(f'<article class="review-card" data-case="{id}"><button type="button" class="dfn-cover review-cover tech-cover" data-detail="{id}" aria-haspopup="dialog" aria-label="{e(r["kr"])} 상세 보기"><span class="dfn-cover-art"><span class="tech-cover-text"><span class="tech-kind">{e(typ)}</span><strong>{e(r["kr"])}</strong><small>{e(metric)}</small></span></span><span class="dfn-cover-tag{priority}">{e(tag)}</span><span class="dfn-cover-cta">보고서 읽기</span></button><div class="review-body"><h3 class="dfn-card-title"><button type="button" class="review-title" data-detail="{id}" aria-haspopup="dialog">{e(old)}</button></h3><p class="tech-date">{e(date)}</p><div class="review-actions"><div class="review-links">{links(arr)}</div><button class="review-action tech-card-report" data-detail="{id}" type="button" aria-haspopup="dialog" aria-label="{e(old)} 보고서">보고서</button></div></div></article>')
  b=f'<span class="tech-mini-label">{label}</span><p class="review-dialog-meta" data-title="{e(r["kr"])}">{e(typ)} · {e(date)} · {e(metric)}</p><div class="report-original"><strong>원문 제목 (영문 또는 원래 언어)</strong>{e(r["en"])}</div>{p(r["lead"],"report-lead")}<p class="review-dialog-meta">한국어 핵심 내용 요약 번역 · 원문 링크와 구분 · 전문 전체 직역 아님</p>'
  b+=sec("01 연구 배경과 선행 연구" if paper else "01 배경 및 문제 정의",p(r['bg']))
  b+=sec("02 핵심 기술 개념과 방법",ul(r['tech']))
  if r.get('diagram'):
   b+=sec("03 핵심 구조 · 자체 재구성 다이어그램",'<div class="report-diagram" role="img" aria-label="'+e(' → '.join(r['diagram']))+'">'+''.join(f'<div class="step">{e(v)}</div>' for v in r['diagram'])+'</div><p class="review-dialog-meta">원문 설명을 이해하기 위한 개념도이며 발표자의 원본 그림 또는 실행 결과가 아닙니다.</p>')
  if paper:
   b+=sec("04 실험 설계 · 비교군 · 왜 이 실험을 했는가",p(r['setup']))
   b+=sec("05 실제 실험 성과 및 수치",p(r['results'],'report-results'))
  else:
   b+=sec("04 근거 및 확인 결과",p(r['evidence']))
  if r.get('visual'):
   shots=''
   for v in r['visual']:
    shots+=f'<figure class="report-shot"><img src="../{e(v["asset"])}" alt="{e(v["caption"])}" loading="lazy" decoding="async" width="{e(v["width"])}" height="{e(v["height"])}"><figcaption>{e(v["caption"])} · <a href="{e(v["source"])}" target="_blank" rel="noopener noreferrer">원본 세미나</a></figcaption></figure>'
   b+=sec("05 실제 발표 자료 및 영상 장면",shots+'<p class="review-dialog-meta">영상에서 확인한 장면인지 공식 슬라이드인지 캡션에 표시합니다. 출처와 확인 범위는 각 보고서에 기재합니다.</p>')
  b+=sec("06 기술적 가치 · 원문 근거",p(r['value'])+p('근거: '+r['value_basis'],'review-dialog-meta'))
  b+=sec("07 한계 · 추가로 검증할 사항",p(r['limits']))
  if r.get('hn'):
   h=r['hn']
   b+=sec("08 Hacker News · 한국어 토론 요약 번역",f'<div class="report-community"><p class="report-hn-title">{e(h["title"])}</p><p class="review-dialog-meta">{e(h["points"])}</p>{ul([name+": "+comment for name,comment in h["items"]])}{link("HN 원문 토론",h["source"])}<p class="review-dialog-meta">확인한 댓글의 의미를 한국어로 요약했습니다. 개별 의견이며 공식 기술 사실 또는 전체 커뮤니티의 합의가 아닙니다.</p></div>')
  else:
   b+=sec("08 Hacker News",p("이번 조사에서 해당 자료와 일치하는 HN 토론은 확인하지 못했습니다. 댓글을 만들어 넣지 않았으며, 기존 출처별 지표는 위에 별도 표시합니다.","review-dialog-meta"))
  if paper:
   b+='<div class="report-scope">'+e(r['evidence'])+'</div>'
  b+=sec("09 원문 및 검증 링크",'<div class="review-links">'+links(arr)+'</div>'+p(r['verification'],'review-dialog-meta'))
  templates.append(f'<template id="{id}">{b}</template>')
 sections.append(f'<section class="review-section" id="{g["id"]}"><header class="review-heading"><h2>{e(g["label"])}</h2><span>{len(cards)}개</span></header><p class="tech-note">{e(g["note"])}</p><div class="review-grid {"review-awards" if g["id"]=="issues" else ""}">{"".join(cards)}</div></section>')
nav=''.join(f'<a class="dfn-control" href="#{g["id"]}">{e(g["label"].split(" · ")[0])} {len(g["items"])}</a>' for g in groups)
audit='<section id="coverage" class="review-section"><header class="review-heading"><h2>조사 범위 및 검증 원칙</h2><span>기술 중심</span></header><div class="tech-audit">'+p(data['window'])+''.join(p(x) for x in data['audit'])+'<table><thead><tr><th>공식 소스</th><th>확인 상태</th></tr></thead><tbody>'+''.join('<tr><td>'+link(x['name'],x['url'])+'</td><td>'+e(x['status'])+'</td></tr>' for x in data['source_checks'])+'</tbody></table></div></section>'
dialog="""<dialog id="review-dialog" aria-labelledby="review-dialog-title"><div class="review-dialog-layout"><header class="review-dialog-header"><h2 id="review-dialog-title"></h2><button class="review-close" type="button" aria-label="보고서 닫기" autofocus>×</button></header><div class="review-dialog-content"></div></div></dialog>"""
js="""<script>const dialog=document.querySelector('#review-dialog'),title=document.querySelector('#review-dialog-title'),content=dialog.querySelector('.review-dialog-content');let last;document.addEventListener('click',e=>{const b=e.target.closest('[data-detail]');if(b){const t=document.getElementById(b.dataset.detail);if(!t)return;last=b;content.replaceChildren(t.content.cloneNode(true));title.textContent=t.content.querySelector('[data-title]').dataset.title;dialog.showModal();dialog.querySelector('.review-dialog-layout').scrollTop=0;}else if((e.target.closest('.review-close')||e.target===dialog)&&dialog.open)dialog.close();});dialog.addEventListener('close',()=>last?.focus());</script>"""
detail=head(day+' 기술 리포트')+f'<body class="dfn-ui review"><a class="dfn-skip" href="#report">본문 바로가기</a><header class="dfn-shell dfn-mast">{brand}<nav class="review-mast-actions"><a class="dfn-control" href="../">목록</a><a class="dfn-control" href="#coverage">수집 정보</a></nav></header><main id="report" class="dfn-shell"><header class="review-intro"><h1>AI·컴퓨터 기술 리포트</h1><time datetime="{day}">{day.replace("-",".")}</time></header><p class="tech-summary"><span class="tech-count">{n}개 기술 레퍼런스 · 필수 기술 이슈/발표 {required}개</span> / {e(data["window"])}. 각 카드 오른쪽의 보고서에서 한국어 요약 번역·기술적 가치·검증 한계·논문 실험·세미나 자료를 확인할 수 있습니다.</p><nav class="tech-nav" aria-label="트랙">{nav}</nav>{"".join(sections)}{audit}</main><footer class="dfn-shell tech-footer">Tech Field Notes · 일일 기술 리포트</footer>{dialog}{"".join(templates)}{js}</body></html>'
(root/'daily').mkdir(exist_ok=True)
(root/'daily'/f'{day}.html').write_text(detail,encoding='utf-8')
from build_archive import build_archive
build_archive(root)
print(f'rendered {n} case cards and {len(templates)} reports · {day}')
