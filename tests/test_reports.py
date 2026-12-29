import unittest, tempfile, json, shutil, subprocess
from pathlib import Path
from validate import validate_issue
from build_archive import build_archive
import hashlib
ROOT=Path(__file__).resolve().parents[1]
class ReportTests(unittest.TestCase):
    def test_initial_preserved(self):
        self.assertEqual(hashlib.sha256((ROOT/'daily/2026-12-29.html').read_bytes()).hexdigest(),'d38cc3c7a03f8c3aef35a0b15590d91d05a1dff5c22bce7f1dbd60226500a57a')
    def fixture(self):
        d={'date':'2099-01-01','window':'Synthetic test only','audit':['fixture'],'source_checks':[{'name':'Example','url':'https://example.com/','status':'fixture'}],'groups':[{'id':g,'label':g,'note':'fixture','items':[]} for g in ['issues','official','papers','engineering','community','talks']],'reports':{}}
        d['groups'][2]['items']=[['test','paper','2099','metric','desc','ap',[['source','https://example.com/paper']]]]
        r=dict(en='Test',kr='테스트',lead='test',bg='test',tech=['test'],evidence='test',value='원문 내 영역',value_basis='Table 1',limits='test',verification='test',reviewed_against_primary=True,full_text_verified=True,setup='test',results='test',diagram=['one','two'])
        d['reports']['test']=r
        return d
    def test_valid(self):validate_issue(self.fixture(),ROOT)
    def test_requires_full_text(self):
        d=self.fixture();d['reports']['test']['full_text_verified']=False
        with self.assertRaises(ValueError):validate_issue(d,ROOT)
    def test_requires_basis(self):
        d=self.fixture();del d['reports']['test']['value_basis']
        with self.assertRaises(ValueError):validate_issue(d,ROOT)
    def test_fails_unreviewed(self):
        d=self.fixture();d['reports']['test']['reviewed_against_primary']=False
        with self.assertRaises(ValueError):validate_issue(d,ROOT)
    def test_blocks_personalization(self):
        d=self.fixture();d['reports']['test']['value']='경섭님의 게임'
        with self.assertRaises(ValueError):validate_issue(d,ROOT)
    def test_new_render_and_archive_preserve_previous(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)
            for name in ['render.py','validate.py','build_archive.py']:shutil.copy(ROOT/name,p/name)
            shutil.copytree(ROOT/'data',p/'data');shutil.copytree(ROOT/'daily',p/'daily')
            (p/'data/issue-2099-01-01.json').write_text(json.dumps(self.fixture()))
            subprocess.run(['python3',str(p/'render.py'),'2099-01-01'],check=True,capture_output=True)
            rendered=(p/'daily/2099-01-01.html').read_text()
            self.assertIn('06 기술적 가치 · 원문 근거',rendered)
            self.assertIn('Table 1',rendered);self.assertIn('Synthetic test only',rendered)
            self.assertNotIn('40C3 영상 프레임은',rendered);self.assertNotIn('비공개 시험 발행',rendered)
            self.assertEqual((p/'daily/2026-12-29.html').read_bytes(),(ROOT/'daily/2026-12-29.html').read_bytes())
            archive=(p/'index.html').read_text();self.assertIn('2099-01-01.html',archive);self.assertIn('2026-12-29.html',archive)
if __name__=='__main__':unittest.main()
