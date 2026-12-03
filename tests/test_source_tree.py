import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("source_gate", pathlib.Path(__file__).parents[1] / "tools/check-source-tree.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class SourceTreeTests(unittest.TestCase):
    def test_artifacts_rejected(self):
        for path in ["runtime/__pycache__/x.pyc", "x.pyo", "x.pyd", "result", "result-foo",
                     "build/x", "dist/x", ".venv/x", "vendor/a.deb", "x.tar.gz", "x.so.1",
                     "x.qcow2", ".env", ".env.private", "x.key", "logs/x.log", "data/x.png"]:
            with self.subTest(path=path):
                self.assertTrue(gate.forbidden(path))

    def test_source_and_approved_illustration_allowed(self):
        for path in ["flake.nix", "runtime/agent.py", "docs/assets/hero.png", "docs/Apache-2.0.txt"]:
            self.assertFalse(gate.forbidden(path))

    def test_local_path_detection(self):
        for data in [b"/" + b"Users/alice/project/x.py", b"/" + b"home/alice/project",
                     b"C:" + b"\\Users\\alice\\code"]:
            self.assertTrue(gate.check(["sample.txt"], lambda _: data))

    def test_disguised_native_file(self):
        self.assertTrue(gate.check(["innocent.txt"], lambda _: b"\x7fELFmore"))

    def test_clean_source(self):
        self.assertEqual([], gate.check(["module.nix"], lambda _: b"{ config, ... }: {}"))


if __name__ == "__main__":
    unittest.main()
