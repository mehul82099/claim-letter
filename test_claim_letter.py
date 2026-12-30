import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

import claim_letter as cl

BASE = [
    "--name", "Asha Rao",
    "--place", "Pune",
    "--email", "asha.rao@example.com",
    "--phone", "+91 90000 00000",
    "--courier", "Delhivery",
    "--awb", "AWB-4471209",
    "--booked", "2026-12-20",
    "--item", "one wireless mouse",
    "--value", "4200",
    "--what", "the box arrived crushed",
]


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = cl.main(list(args))
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 2
        return code, out.getvalue(), err.getvalue()

    def letter(self, *extra):
        return self.run_cli("letter", *(BASE + list(extra)))


class TestLetter(Case):
    def test_letter_prints(self):
        code, out, err = self.letter()
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(out.splitlines()[0], "Subject: claim for consignment AWB-4471209 booked 2026-12-20 with Delhivery")
        self.assertIn("What was in it: one wireless mouse.", out)
        self.assertIn("Value declared and paid for: Rs 4200.00.", out)
        self.assertIn("What happened: the box arrived crushed.", out)
        self.assertIn("What I am asking for: refund of Rs 4200.00 within 15 days of this letter.", out)
        self.assertTrue(out.rstrip().endswith("Asha Rao\nPune"))

    def test_replacement_ask(self):
        _, out, _ = self.letter("--ask", "replacement", "--days", "30")
        self.assertIn("replacement of Rs 4200.00 within 30 days", out)

    def test_bad_ask(self):
        code, _, err = self.letter("--ask", "apology")
        self.assertEqual(code, 2)
        self.assertIn("--ask must be one of refund, replacement", err)

    def test_days_out_of_range(self):
        code, _, err = self.letter("--days", "0")
        self.assertEqual(code, 2)
        self.assertIn("between 1 and 90", err)

    def test_value_format(self):
        code, _, err = self.run_cli("letter", *(BASE[:17] + ["4,200"] + BASE[18:]))
        self.assertEqual(code, 2)
        self.assertIn("needs an amount", err)

    def test_zero_value(self):
        code, _, err = self.run_cli("letter", *(BASE[:17] + ["0"] + BASE[18:]))
        self.assertEqual(code, 2)
        self.assertIn("more than zero", err)

    def test_bad_date(self):
        code, _, err = self.run_cli("letter", *(BASE[:13] + ["20-12-2026"] + BASE[14:]))
        self.assertEqual(code, 2)
        self.assertIn("needs a date as YYYY-MM-DD", err)

    def test_impossible_date(self):
        code, _, err = self.run_cli("letter", *(BASE[:13] + ["2026-02-30"] + BASE[14:]))
        self.assertEqual(code, 2)
        self.assertIn("is not a real date", err)

    def test_blank_field(self):
        code, _, err = self.run_cli("letter", *(BASE[:3] + ["   "] + BASE[4:]))
        self.assertEqual(code, 2)
        self.assertIn("--place is required", err)

    def test_missing_required_flag(self):
        code, _, err = self.run_cli("letter", "--name", "Asha Rao")
        self.assertEqual(code, 2)


class TestOutFile(Case):
    def test_writes_file(self):
        target = os.path.join(self.dir, "claim.txt")
        code, out, err = self.letter("--out", target)
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertTrue(out.startswith("wrote ") and out.rstrip().endswith(target))
        with open(target, encoding="utf-8") as handle:
            written = handle.read()
        self.assertTrue(written.startswith("Subject: claim for consignment AWB-4471209"))
        self.assertTrue(written.endswith("Asha Rao\nPune\n"))

    def test_refuses_to_overwrite(self):
        target = os.path.join(self.dir, "claim.txt")
        self.letter("--out", target)
        code, _, err = self.letter("--out", target)
        self.assertEqual(code, 2)
        self.assertIn("already exists", err)


class TestUsage(Case):
    def test_no_command(self):
        code, _, err = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("letter", err)


if __name__ == "__main__":
    unittest.main()
