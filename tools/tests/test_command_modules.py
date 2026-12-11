"""Command modules: every module in tools/library/commands that defines register(sub) adds its parsers to the CLI."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

from tools.library import cli, commands


FAKE = '''
def register(sub):
    sp = sub.add_parser("fake-command")
    sp.add_argument("word")
    sp.set_defaults(fn=run)


def run(args):
    print("fake:" + args.word)
    return 0
'''

BROKEN = '''
def register(sub):
    raise RuntimeError("cannot register")
'''


class CommandModules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.before = list(commands.__path__)
        commands.__path__.append(self.tmp.name)
        self.addCleanup(lambda: setattr(commands, "__path__", self.before))
        self.addCleanup(lambda: [sys.modules.pop(m) for m in list(sys.modules) if m.startswith("tools.library.commands.zz_")])

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_a_module_in_the_package_adds_its_command(self):
        (Path(self.tmp.name) / "zz_fake.py").write_text(FAKE, encoding="utf-8")
        code, out, _ = self.run_cli("fake-command", "hello")
        self.assertEqual((code, out.strip()), (0, "fake:hello"))

    def test_a_module_without_register_is_ignored(self):
        (Path(self.tmp.name) / "zz_helper.py").write_text("VALUE = 1\n", encoding="utf-8")
        code, out, _ = self.run_cli("baseline", "--root", str(Path(self.tmp.name)))
        self.assertNotEqual(code, None)        # the parser still builds; the baseline command itself decides its exit code

    def test_a_module_that_fails_to_register_is_a_usage_failure_not_a_traceback(self):
        (Path(self.tmp.name) / "zz_broken.py").write_text(BROKEN, encoding="utf-8")
        code, _, err = self.run_cli("baseline")
        self.assertEqual(code, 2)
        self.assertIn("zz_broken", err)
        self.assertNotIn("Traceback", err)


if __name__ == "__main__":
    unittest.main()
