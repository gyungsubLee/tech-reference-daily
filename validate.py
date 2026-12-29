"""Structural gate; semantic source review is required separately (see EDITORIAL.md)."""
from pathlib import Path
from urllib.parse import urlparse
from datetime import date
import json,sys,re
GROUPS={'issues','official','papers','engineering','community','talks'}
def need(ok,msg):
    if not ok: raise ValueError(msg)
def secure_url(s):
    p=urlparse(s)
    return p.scheme=='https' and bool(p.hostname) and not p.username and not p.password
def validate_issue(d,root):
    need(date.fromisoformat(d['date']).isoformat()==d['date'],'valid date')
    need(bool(d.get('window')) and bool(d.get('audit')) and bool(d.get('source_checks')),'date-specific coverage')
    need(all(c.get('name') and secure_url(c['url']) and c.get('status') for c in d['source_checks']),'source coverage status')
    ids=[g['id'] for g in d['groups']]
    need(set(ids)==GROUPS and len(ids)==len(GROUPS),'six track groups')
    keys=[];sources=set()
    for g in d['groups']:
        for a in g['items']:
            need(len(a)==7,'card format')
            name=a[0];keys.append(name)
            need(a[6] and all(secure_url(u) for _,u in a[6]),f'{name}: source links')
            canonical=a[6][0][1].split('#')[0]
            need(canonical not in sources,f'{name}: duplicate primary URL')
            sources.add(canonical)
            r=d['reports'][name]
            for k in ('en','kr','lead','bg','tech','evidence','value','value_basis','limits','verification'):
                need(bool(r.get(k)),f'{name}: missing {k}')
            need(r.get('reviewed_against_primary') is True,f'{name}: semantic review required')
            need(not any(x in r['value'] for x in ('경섭님','당신의 프로젝트','우리 작업','사용자님','개인 프로젝트')),f'{name}: personal extrapolation')
            if g['id']=='papers':
                need(r.get('full_text_verified') is True and r.get('setup') and r.get('results'),f'{name}: full paper methods/results')
            if g['id']=='talks':
                need(r.get('seminar') is True,f'{name}: seminar flag')
            if r.get('hn'):
                need(urlparse(r['hn']['source']).hostname=='news.ycombinator.com' and r['hn']['items'],f'{name}: HN actual thread')
            for v in r.get('visual',[]):
                ap=Path(v['asset'])
                need(not ap.is_absolute() and '..' not in ap.parts and str(ap).startswith('assets/talks/'+d['date']+'/'),f'{name}: date-scoped image')
                need((root/ap).is_file() and (root/ap).stat().st_size<500_000 and secure_url(v['source']) and v.get('caption') and v.get('width') and v.get('height'),f'{name}: verified optimized source image')
    need(len(keys)==len(set(keys)) and set(keys)==set(d['reports']),'unique matching items and reports')
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    validate_issue(json.loads((root/'data'/f'issue-{sys.argv[1]}.json').read_text()),root)
    print('Structural validation passed. Primary-source semantic review must also pass.')
