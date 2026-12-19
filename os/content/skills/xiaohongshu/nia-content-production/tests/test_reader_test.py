import sys, unittest, json, hashlib, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import reader_test as r

class Cases(unittest.TestCase):
    def setUp(self):
        self.post={'body':'订单有效。先问门店。','slides':[{'title':'订单有效','text':'航班已经延误'},{'text':'超出延时上限，先问门店。'}]}
        self.bundle={'sources':[dict(kind='official',locator='airport')]}
        self.brief=dict(reader='旅客',choice='取车',distinctive='跨日',conflict='订单有效',payoff='先问门店',
                        counterexample='超出延时',failure='白跑',next_test='回访',
                        units=[dict(adds='困境',anchor='航班已经延误'),dict(adds='答案',anchor='超出延时上限')])
    def test_read(self):
        self.assertFalse(r.review(self.post,self.bundle,self.brief,[])['human_approved'])
    def test_bad(self):
        for field in ['conflict','payoff','counterexample','experiment','units']:
            with self.subTest(field=field),self.assertRaises(ValueError):
                r.review(self.post,self.bundle,dict(self.brief,**{field:'missing'}),[])
    def test_repeated(self):
        self.brief['units'][1]['adds']='困境'
        with self.assertRaises(ValueError):r.review(self.post,self.bundle,self.brief,[])
    def test_zero(self):
        rec=dict(kind='performance',reads=0,saves=0,follows=0,published_id='p',window='24h')
        self.assertIsNone(r.retrospective([rec])['windows'][0]['saves_per_read'])
        self.assertEqual(len(r.retrospective([rec,dict(rec,window='7d')])['windows']),2)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json'
            path.write_text(json.dumps(dict(name='test',model='m',usage={'n':1},answer='answer',observed_at='time',instruction='test')))
            ref=dict(file='r.json',sha256=hashlib.sha256(path.read_bytes()).hexdigest(),excerpt='answer',boundary='limit')
            self.assertTrue(r.load_observations(tmp,dict(observations=[ref])))
            path.write_text('{}')
            with self.assertRaises(ValueError):r.load_observations(tmp,dict(observations=[ref]))
