import copy,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from main import evaluate
BASE=json.loads(Path(__file__).with_name('demo.json').read_text())
def ready():
    d=copy.deepcopy(BASE)
    d["observations"]=[dict(tray_id=d["tray_id"],scan_id=d["scan_id"],spec_revision=d["spec_revision"],slot=x["slot"],part_id=x["part_id"],photo_ref="photo-"+x["slot"],verdict="PASS") for x in d["expected"]]
    return d
class Tests(unittest.TestCase):
    def test_demo(self):
        r=evaluate(BASE)
        self.assertEqual((r["status"],r["verified_pass"],r["expected_slots"],r["duplicates_ignored"]),("HOLD",2,6,1))
        self.assertEqual([x["status"] for x in r["rows"]],["VERIFIED_PASS","HOLD","HOLD","HOLD","HOLD","VERIFIED_PASS"])
    def test_ready(self):
        self.assertEqual(evaluate(ready())["status"],"READY")
    def test_no_evidence(self):
        d=ready(); d["observations"]=[]
        self.assertEqual(evaluate(d)["verified_pass"],0)
    def test_conflict(self):
        d=ready();x=dict(d["observations"][0],verdict="FAIL");d["observations"].append(x)
        self.assertIn("CONFLICTING_VERDICTS",evaluate(d)["rows"][0]["reasons"])
    def test_fail(self):
        d=ready();d["observations"][0]["verdict"]="FAIL"
        self.assertIn("OBSERVED_FAIL",evaluate(d)["rows"][0]["reasons"])
    def test_wrong_identity(self):
        for key in ("tray_id","scan_id","spec_revision","part_id"):
            d=ready();d["observations"][0][key]="other"
            self.assertEqual(evaluate(d)["rows"][0]["status"],"HOLD")
    def test_old_and_current(self):
        d=ready();d["observations"].append(dict(d["observations"][0],spec_revision="r1"))
        self.assertIn("STALE_OR_WRONG_IDENTITY",evaluate(d)["rows"][0]["reasons"])
    def test_unexpected(self):
        d=ready();d["observations"].append(dict(d["observations"][0],slot="99",photo_ref="p99",part_id="p99"))
        r=evaluate(d); self.assertEqual((r["status"],r["unexpected_slots"]),("HOLD",["99"]))
    def test_duplicate_manifest(self):
        d=ready();d["expected"].append(d["expected"][0])
        with self.assertRaises(ValueError): evaluate(d)
    def test_bad_fields(self):
        for bad in (None,True,[],{},{"verdict":"MAYBE"}):
            d=ready();d["observations"].append(bad)
            with self.assertRaises(ValueError): evaluate(d)
    def test_order_invariance(self):
        d=copy.deepcopy(BASE);d["observations"].reverse();d["expected"].reverse()
        self.assertEqual(evaluate(d),evaluate(BASE))
    def cli(self,content):
        with tempfile.TemporaryDirectory() as p:
            f=Path(p)/"test.json";f.write_text(content)
            r=subprocess.run([sys.executable,str(Path(__file__).with_name("main.py")),str(f)],capture_output=True,text=True)
            return r.returncode,json.loads(r.stdout)
    def test_cli(self):
        self.assertEqual(self.cli(json.dumps(ready()))[0],0)
        self.assertEqual(self.cli(json.dumps(BASE))[0],1)
        for bad in ('{','null','{"a":1,"a":2}','['*15000+']'*15000):
            code,r=self.cli(bad);self.assertEqual((code,r["status"]),(2,"INVALID"))
if __name__=="__main__":unittest.main()
