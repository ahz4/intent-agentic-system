import contextlib, io, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import intent_core.core as core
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


class InitializerSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def snapshot_files(self, path):
        return {
            entry.relative_to(path): entry.read_bytes()
            for entry in path.rglob("*")
            if entry.is_file()
        }

    def test_initializes_new_empty_project(self):
        project = self.root / "empty"
        project.mkdir()

        intent = init_project(project)

        self.assertEqual(intent, project / "INTENT")
        self.assertTrue((intent / "STRUCTURE.md").read_text(encoding="utf-8").startswith("# INTENT project map"))
        config = json.loads((intent / "intent-config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["intent_core_version"], "0.1.0")
        graph = json.loads((intent / "graph/graph.json").read_text(encoding="utf-8"))
        self.assertEqual(graph["nodes"], [])
        self.assertEqual(graph["relationships"], [])
        self.assertTrue((intent / "graph/schema.json").is_file())
        for directory in core.CORE_DIRS:
            self.assertTrue((intent / directory).is_dir())

    def test_initializes_when_intent_is_absent_and_preserves_project_files(self):
        project = self.root / "existing-project"
        project.mkdir()
        user_file = project / "app.py"
        user_file.write_text("user-owned content\n", encoding="utf-8")

        init_project(project)

        self.assertEqual(user_file.read_text(encoding="utf-8"), "user-owned content\n")
        self.assertTrue((project / "INTENT/graph/graph.json").is_file())

    def test_refuses_nonempty_intent_and_force_option_without_changes(self):
        project = self.root / "nonempty"
        intent = project / "INTENT"
        intent.mkdir(parents=True)
        user_file = intent / "notes.txt"
        user_file.write_bytes(b"keep this")
        before = self.snapshot_files(intent)

        with self.assertRaisesRegex(ValueError, "already exists"):
            init_project(project)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
            core.main(["init", str(project), "--force-empty"])

        self.assertEqual(result.exception.code, 2)
        self.assertEqual(self.snapshot_files(intent), before)
        self.assertEqual(user_file.read_bytes(), b"keep this")

    def test_refuses_existing_empty_intent_directory(self):
        project = self.root / "empty-intent"
        intent = project / "INTENT"
        intent.mkdir(parents=True)

        with self.assertRaisesRegex(ValueError, "already exists"):
            init_project(project)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            core.main(["init", str(project), "--force-empty"])

        self.assertEqual(list(intent.iterdir()), [])

    def test_refuses_existing_expected_files_without_changes(self):
        project = self.root / "existing-files"
        intent = project / "INTENT"
        (intent / "graph").mkdir(parents=True)
        contents = {
            "STRUCTURE.md": b"custom structure",
            "intent-config.json": b'{"custom":true}',
            "graph/schema.json": b'{"custom":"schema"}',
            "graph/graph.json": b'{"custom":"graph"}',
        }
        for relative, content in contents.items():
            (intent / relative).write_bytes(content)
        before = self.snapshot_files(intent)

        with self.assertRaisesRegex(ValueError, "already exists"):
            init_project(project)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            core.main(["init", str(project), "--force-empty"])

        self.assertEqual(self.snapshot_files(intent), before)

    def test_removed_force_option_does_not_create_intent(self):
        project = self.root / "no-intent"
        project.mkdir()

        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as result:
            core.main(["init", str(project), "--force-empty"])

        self.assertEqual(result.exception.code, 2)
        self.assertFalse((project / "INTENT").exists())

    def test_refuses_intent_file_without_modifying_it(self):
        project = self.root / "intent-file"
        project.mkdir()
        intent = project / "INTENT"
        intent.write_bytes(b"not a directory")

        with self.assertRaisesRegex(ValueError, "not a directory"):
            init_project(project)

        self.assertEqual(intent.read_bytes(), b"not a directory")

    def test_refuses_symlinked_intent_without_modifying_target(self):
        project = self.root / "symlink-project"
        project.mkdir()
        target = self.root / "external"
        target.mkdir()
        user_file = target / "keep.txt"
        user_file.write_bytes(b"external user data")
        try:
            (project / "INTENT").symlink_to(target, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"cannot create symlink in this environment: {error}")

        with self.assertRaisesRegex(ValueError, "symlink"):
            init_project(project)

        self.assertEqual(user_file.read_bytes(), b"external user data")
        self.assertEqual(list(target.iterdir()), [user_file])

    def test_failure_during_publish_rolls_back_only_new_output(self):
        project = self.root / "publish-failure"
        project.mkdir()
        user_file = project / "app.py"
        user_file.write_bytes(b"untouched application data")
        real_link = os.link
        link_count = 0

        def fail_on_second_link(source, destination):
            nonlocal link_count
            link_count += 1
            if link_count == 2:
                raise OSError("injected publish failure")
            return real_link(source, destination)

        with patch.object(core.os, "link", side_effect=fail_on_second_link):
            with self.assertRaisesRegex(OSError, "injected publish failure"):
                init_project(project)

        self.assertEqual(user_file.read_bytes(), b"untouched application data")
        self.assertFalse((project / "INTENT").exists())
        self.assertEqual(list(project.iterdir()), [user_file])

if __name__ == "__main__": unittest.main()
