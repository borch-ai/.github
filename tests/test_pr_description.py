"""Unit tests for the embedded issue-link validator in pr-description.yml."""

from pathlib import Path
import re
import subprocess
import sys
import textwrap
import unittest

WORKFLOW_PATH = (
    Path(__file__).resolve().parent.parent
    / ".github"
    / "workflows"
    / "pr-description.yml"
)


def extract_issue_link_script() -> str:
    """Extract the inline Python script from the Check PR Body for Linked Issue step."""
    content = WORKFLOW_PATH.read_text(encoding="utf-8")
    match = re.search(
        r"python3 - <<'PY'\n(.*?)\n\s*PY\b",
        content,
        flags=re.DOTALL,
    )
    if not match:
        raise AssertionError("Could not find inline python3 <<'PY' block in pr-description.yml")
    return textwrap.dedent(match.group(1))


class TestPrDescriptionIssueLinkCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.script = extract_issue_link_script()

    def run_check(
        self, pr_body: str, require_issue_link: str = "true"
    ) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-c", self.script],
            env={
                "PR_BODY": pr_body,
                "REQUIRE_ISSUE_LINK": require_issue_link,
            },
            capture_output=True,
            text=True,
            check=False,
        )

    def test_default_input_requires_issue_link(self) -> None:
        content = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertRegex(
            content,
            r"require_issue_link:\n(?:\s+\w+:.*\n)*?\s+type:\s*boolean\n\s+default:\s*true\b",
        )
        self.assertRegex(
            content,
            r"- name:\s*Check PR Body for Linked Issue\n\s+if:\s*inputs\.require_issue_link\b",
        )

    def test_require_issue_link_false_skips_validation(self) -> None:
        result = self.run_check("## Overview\nNo issue link here.\n", require_issue_link="false")
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("disabled", result.stdout)

    def test_valid_issue_references_pass(self) -> None:
        valid_bodies = [
            "## Related Issues\n\nCloses #46\n",
            "## Related Issues\n\n- Fixes: #12\n",
            "## Related Issues\n\n**Resolves #79**\n",
            "## Related Issues\n\nRelates to borch-ai/.github#70\n",
            "## Related Issues\n\nPart of borch-ai/lighthouse#45\n",
            "## Related Issues\n\nTracks https://github.com/borch-ai/lighthouse/issues/46\n",
            "## Related Issues\n\nCloses [#46](https://github.com/borch-ai/lighthouse/issues/46)\n",
            "## Related Issues\n\nRef #9\n",
        ]
        for body in valid_bodies:
            with self.subTest(body=body):
                result = self.run_check(body)
                self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_valid_no_issue_escape_hatch_passes(self) -> None:
        valid_bodies = [
            "## Related Issues\n\nNo-Issue: fix typo in README\n",
            "## Related Issues\n\n- no-issue: bump comment wording\n",
            "## Related Issues\n\n* No-Issue: hotfix link\n",
            "## Related Issues\n\nNo-Issue: fix typo in `README.md`\n",
        ]
        for body in valid_bodies:
            with self.subTest(body=body):
                result = self.run_check(body)
                self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_missing_or_spoofed_issue_links_fail(self) -> None:
        invalid_bodies = [
            "",
            "## Overview\nSmall tweak\n\n## Related Issues\n",
            "## Related Issues\n<!-- Link issues using Closes #123 -->\n",
            "## Related Issues\n<!--\nCloses #99\n-->\n",
            "## Overview\n```markdown\nCloses #99\n```\n",
            "## Overview\n~~~\nFixes #42\n~~~\n",
            "## Overview\nExample syntax like `Closes #123` in inline code should not pass.\n",
            "## Overview\nMultiline inline code `\nCloses #123\n` should not pass.\n",
            "## Overview\nDouble backtick ``\nFixes #456\n`` should not pass.\n",
            "## Related Issues\nCloses #XX\n",
            "## Related Issues\nCloses #0\n",
            "## Related Issues\nNo-Issue:\n",
            "## Related Issues\nNo-Issue: tmp\n",
            "## Related Issues\nNo-Issue: a    \n",
            "## Related Issues\nNo-Issue: a b c\n",
            "## Related Issues\nNo-Issue: `tmp reason`\n",
        ]
        for body in invalid_bodies:
            with self.subTest(body=body):
                result = self.run_check(body)
                self.assertNotEqual(result.returncode, 0, msg=f"Expected failure for: {body!r}")
                self.assertIn("::error::", result.stdout)


if __name__ == "__main__":
    unittest.main()
