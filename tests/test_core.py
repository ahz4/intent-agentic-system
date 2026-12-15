import json, tempfile, unittest
from pathlib import Path
from intent_core.core import init_project, validate, ripple

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        init_project(self.root)
        (self.root / "app.py").write_text("# demo\n", encoding="utf-8")
        graph = {"schema_version":"1.0.0", "metadata":{}, "nodes":[
            {"id":"feature:checkout","type":"feature","label":"Checkout","status":"active","paths":["app.py"]},
            {"id":"service:payments","type":"service","label":"Payments","status":"active"},
            {"id":"feature:refunds","type":"feature","label":"Refunds","status":"active"}],
            "relationships":[
            {"id":"rel:checkout-payments","from":"feature:checkout","to":"service:payments","type":"uses","status":"verified","evidence":[{"kind":"source_reference","path":"app.py","locator":"payment call"}]},
            {"id":"rel:payments-refunds","from":"service:payments","to":"feature:refunds","type":"depends_on","status":"verified","evidence":[{"kind":"decision","locator":"refund flow uses payment transaction"}]}]}
        (self.root/"INTENT/graph/graph.json").write_text(json.dumps(graph), encoding="utf-8")
    def tearDown(self): self.tmp.cleanup()
    def test_validate_passes(self): self.assertEqual(validate(self.root)[0], [])
    def test_ripple_expands_indirectly(self):
        report = ripple(self.root, "feature:checkout")
        self.assertEqual([x["node_id"] for x in report["impacts"]], ["service:payments", "feature:refunds"])
    def test_unverified_excluded_by_default(self):
        p=self.root/"INTENT/graph/graph.json"; g=json.loads(p.read_text()); g["relationships"][0]["status"]="uncertain"; p.write_text(json.dumps(g))
        self.assertEqual(ripple(self.root,"feature:checkout")["impacts"], [])
    def test_broken_reference_fails(self):
        p=self.root/"INTENT/graph/graph.json"; g=json.loads(p.read_text()); g["relationships"][0]["to"]="missing"; p.write_text(json.dumps(g))
        self.assertTrue(validate(self.root)[0])
    def test_missing_top_level_field_fails(self):
        p=self.root/"INTENT/graph/graph.json"; g=json.loads(p.read_text()); del g["relationships"]; p.write_text(json.dumps(g))
        self.assertTrue(any("top-level field 'relationships'" in e for e in validate(self.root)[0]))

if __name__ == "__main__": unittest.main()
