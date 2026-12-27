"""End-to-end fixtures run with Duvet 0.4.2 on PATH and disposable projects."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills/openspec-duvet"
sys.path.insert(0, str(SKILL / "scripts"))
import check_requirements as checker  # noqa: E402

SPEC = "openspec/specs/pagination/spec.md"
DELTA = "openspec/changes/add-page/specs/pagination/spec.md"
REMOVAL = "openspec/changes/drop-page/specs/old/spec.md"
ARCHIVE = "openspec/changes/archive/old/specs/pagination/spec.md"
STRICT = ["duvet", "report", "--ci", "--require-citations", "--require-tests"]


class Requirements(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name, "project")
        shutil.copytree(
            SKILL / "assets/example",
            self.root,
            ignore=shutil.ignore_patterns("requirements", "reports"),
        )

    def write(self, name, body):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def run_check(self, *args, code=0):
        cmd = [sys.executable, "-I", checker.__file__, "--root", self.root, *args]
        result = subprocess.run(cmd, text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def test_strict_with_matching_quotes(self):
        subprocess.run(STRICT, cwd=self.root, check=True, capture_output=True)
        self.assertEqual(len(self.run_check("--print-inventory").stdout.splitlines()), 1)
        for name in (SPEC, "pages.mjs", "pages.test.mjs"):
            path = self.root / name
            self.write(name, path.read_text().replace("MUST", "must"))
        # Each report starts clean. Put the previous output back to challenge the checker.
        out = self.root / ".duvet/requirements"
        prior = self.root / "old"
        out.rename(prior)
        subprocess.run(STRICT, cwd=self.root, check=True, capture_output=True)
        self.assertFalse(list(out.rglob("*.toml")))
        prior.rename(out)
        failure = self.run_check(code=1)
        self.assertIn("Page count: body needs uppercase", failure.stderr)
        self.assertIn("got 0", failure.stderr)
        self.assertIn("matched Duvet quotes: 0", self.run_check("--advisory").stderr)
        self.assertTrue(list(out.rglob("*.toml")))

    def test_body_only(self):
        self.write(
            SPEC,
            """## Requirements
### Requirement: MUST in title
The result must be stable.
<!--
### Requirement: fake
Clients SHALL fake it.
-->
<!-- MUST --> `MUST` and "SHALL" and [a link](MUST)
<code>MUST</code> and 'SHALL'
> Clients MUST ignore this.
Example:
Clients SHALL ignore this.

Example: clients SHALL ignore this.
    Clients MUST ignore this too.
~~~md
### Requirement: Fake
SHALL ignore.
~~~
```
MUST ignore.
```
#### Scenario: MUST fail
- **THEN** it SHALL fail
""",
        )
        output = self.run_check("--print-inventory", code=1)
        self.assertIn("body needs uppercase", output.stderr)
        self.assertIn("requirements checked: 1", output.stderr)
        self.assertEqual(output.stdout, "")

    def test_strength_and_warnings(self):
        self.write(
            SPEC,
            """## Requirements
### Requirement: 保留数据
系统 SHALL NOT 删除记录。 Clients MUST retain data.
Clients SHOULD retry. Clients MAY wait. A reply is REQUIRED.
This may help.
""",
        )
        output = self.run_check("--print-inventory")
        self.assertIn("multiple keywords", output.stderr)
        self.assertIn("mixed/lowercase", output.stderr)
        levels = [json.loads(line)[2] for line in output.stdout.splitlines()]
        self.assertCountEqual(levels, ["MUST", "SHOULD", "MAY", "MUST"])
        self.write(
            SPEC,
            """## Requirements
### Requirement: Retry
The app SHOULD NOT retry. The app MAY stop.
### Requirement: Optional
This is OPTIONAL. A reply is REQUIRED.
### Requirement: Word boundaries
系统MUST等待. MUSTARD is tasty. We Must wait.
""",
        )
        output = self.run_check(code=1)
        self.assertEqual(output.stderr.count("body needs uppercase"), 3)

    def test_scope(self):
        self.write(
            DELTA,
            """## ADDED Requirements
### Requirement: Add
X MUST NOT fail.
## MODIFIED Requirements
### Requirement: Edit
Y SHALL wait.
## REMOVED Requirements
### Requirement: Drop
X must disappear.
## RENAMED Requirements
### Requirement: Move
Z may move.
""",
        )
        self.write(REMOVAL, "## REMOVED Requirements\n### Requirement: Drop\n")
        self.write(ARCHIVE, "## Requirements\n### Requirement: Skip\n")
        self.assertIn("requirements checked: 1", self.run_check().stderr)
        config = "".join(
            f'[[specification]]\nsource = "{s}"\nformat = "markdown"\n'
            for s in (DELTA, REMOVAL, ARCHIVE, SPEC, "other.md")
        )
        self.write("generated.toml", config)
        self.assertIn(
            "requirements checked: 3", self.run_check("--config", "generated.toml").stderr
        )
        self.assertIn(
            "requirements checked: 2", self.run_check("--spec", DELTA, "--spec", REMOVAL).stderr
        )
        self.assertIn("empty scope", self.run_check("--spec", REMOVAL, code=2).stderr)
        self.assertIn("SKIPPED", self.run_check("--lint-only", "--duvet", "missing").stderr)

    def test_bad_inputs_always_error(self):
        self.write("broken", "[[specification]")
        self.write("empty", "")
        for opts in (
            ("--spec", "../" + SPEC),
            ("--config", "broken"),
            ("--config", "empty"),
            ("--baseline", "empty"),
            ("--baseline", "unavailable"),
            ("--duvet", "unavailable"),
            ("--spec", ARCHIVE),
            ("--spec", DELTA),
        ):
            with self.subTest(opts=opts):
                self.assertIn("error:", self.run_check("--advisory", *opts, code=2).stderr)
        self.write(SPEC, "## Requirements\n### Requirement: X {#../../oops}\nX MUST wait.")
        self.assertIn("attributes", self.run_check(code=2).stderr)
        self.write(SPEC, "## Requirements\n### Requirement: X\nX MUST wait.")
        self.assertIn(
            "extraction failed",
            self.run_check("--duvet", sys.executable, "--advisory", code=2).stderr,
        )

    def test_repeated_quote_positions(self):
        title = "Requirement: Repeat"
        text = f"## Requirements\n### {title}\n\nSome Clients MUST wait.\n\nClients MUST wait."
        # The short quote first occurs as the suffix of the longer quote.
        self.write(SPEC, text)
        self.assertEqual(len(self.run_check("--print-inventory").stdout.splitlines()), 2)

        text = text.replace("Some Clients", "Clients")
        req = checker.requirements(SPEC, text)[title]
        sections = checker.extract(shutil.which("duvet"), SPEC, text)
        quotes = sections[title][0]["spec"]
        # Duvet 0.4.2 deduplicates exact repeats. One quote cannot cover two positions.
        self.assertEqual(len(quotes), 1)
        with patch.object(checker, "log"):
            self.assertTrue(checker.audit(SPEC, req, sections, set()))
            quotes.append(quotes[0].copy())
            self.assertFalse(checker.audit(SPEC, req, sections, set()))

    def test_real_extractor_skips_one_keyword(self):
        # Duvet 0.4.2 filters keywords immediately followed by a double quote.
        self.write(SPEC, '## Requirements\n### Requirement: Partial\nA MUST wait. B SHALL" stop.')
        output = self.run_check("--print-inventory", code=1)
        self.assertIn("missing extracted obligation near 'SHALL", output.stderr)
        self.assertEqual(len(output.stdout.splitlines()), 1)

    def test_individual_quote_loss_and_swapped_sections(self):
        text = """## Requirements
### Requirement: A
Clients MUST wait. Clients SHALL NOT leave.
### Requirement: B
Clients MUST reply.
"""
        self.write(SPEC, text)
        self.assertEqual(len(self.run_check("--print-inventory").stdout.splitlines()), 3)
        sections = checker.extract(shutil.which("duvet"), SPEC, text)
        first, second = checker.requirements(SPEC, text).values()
        a, b = sections[first.title][0]["spec"], sections[second.title][0]["spec"]
        a[1], b[0] = b[0], a[1]
        with patch.object(checker, "log") as log:
            self.assertTrue(checker.audit(SPEC, first, sections, set()))
            self.assertTrue(checker.audit(SPEC, second, sections, set()))
            self.assertIn(
                "missing extracted obligation near 'SHALL NOT leave.", str(log.call_args_list)
            )

    def test_reviewed_baseline(self):
        body = """## Requirements
### Requirement: One
A MUST wait. B MUST NOT leave.
### Requirement: Two
C SHALL stop.
"""
        self.write(SPEC, body)
        original = self.run_check("--print-inventory").stdout
        self.write("reviewed.jsonl", original)
        self.run_check("--baseline", "reviewed.jsonl")
        for before, after in (
            (" B MUST NOT leave.", ""),
            ("MUST NOT", "SHOULD NOT"),
            ("MUST NOT", "MUST"),
            ("One", "Other"),
            ("B MUST NOT leave.", "D MUST stay."),
        ):
            with self.subTest(change=after):
                self.write(SPEC, body.replace(before, after))
                output = self.run_check("--baseline", "reviewed.jsonl", code=1)
                self.assertIn("lost or changed", output.stderr)
                self.assertIn(
                    "findings", self.run_check("--baseline", "reviewed.jsonl", "--advisory").stderr
                )
        self.write(DELTA, body.replace("## Requirements", "## ADDED Requirements"))
        output = self.run_check("--spec", DELTA, "--baseline", "reviewed.jsonl", code=1)
        self.assertIn("lost or changed", output.stderr)
        self.assertEqual((self.root / "reviewed.jsonl").read_text(), original)


if __name__ == "__main__":
    unittest.main()
