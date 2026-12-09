import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qnxscope.audit import audit_buildfile, audit_c_source, audit_makefile, audit_tree, score

ROOT = Path(__file__).resolve().parents[1]

class TestBuildfile(unittest.TestCase):
    def test_missing_kernel_and_startup(self):
        rules = {f.rule for f in audit_buildfile("/sbin/foo &\n", "x.build")}
        self.assertTrue({"QNX001", "QNX002", "QNX005"} <= rules)
    def test_debug_tools_and_duplicates(self):
        text = "startup-x86\nprocnto\nslogger2\n/sbin/devb-eide &\n/sbin/devb-eide &\nqconn &\n"
        rules = {f.rule for f in audit_buildfile(text, "x.build")}
        self.assertIn("QNX004", rules); self.assertIn("QNX006", rules)

class TestCSource(unittest.TestCase):
    def test_priority_inversion_and_msgsend(self):
        src = "pthread_mutex_init(&m, NULL);\nMsgSend(c, 0,0,0,0);\n"
        rules = {f.rule for f in audit_c_source(src, "a.c")}
        self.assertEqual(rules, {"QNX101", "QNX103"})
    def test_isr_blocking(self):
        src = "const struct sigevent *isr_handler(void *a, int id) {\n printf(\"x\");\n}\n"
        self.assertIn("QNX102", {f.rule for f in audit_c_source(src, "a.c")})
    def test_clean_source(self):
        src = (ROOT / "examples/clean-ifs/app.c").read_text()
        self.assertEqual(audit_c_source(src, "app.c"), [])

class TestTree(unittest.TestCase):
    def test_demo_scores_low_clean_scores_100(self):
        demo = audit_tree(ROOT / "examples/demo-ifs")
        clean = audit_tree(ROOT / "examples/clean-ifs")
        self.assertGreaterEqual(len(demo), 6)
        self.assertLess(score(demo), 70)
        self.assertEqual(clean, [])
        self.assertEqual(score(clean), 100)
    def test_makefile(self):
        self.assertEqual(len(audit_makefile("CC=gcc\n", "common.mk")), 1)
        self.assertEqual(audit_makefile("CC=qcc -Vgcc_ntoaarch64le\n", "common.mk"), [])

if __name__ == "__main__":
    unittest.main()
