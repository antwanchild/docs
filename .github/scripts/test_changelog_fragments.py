"""Regression tests for per-site fragment consumption and release planning."""

from datetime import date
from pathlib import Path
import tempfile
import unittest

from changelog_fragments import merge_fragments, parse_fragment, read_fragments
from wiki_release import plan_blog_release, plan_wiki_release


class FragmentTests(unittest.TestCase):
    """Check fragment validation, release planning and safe retry behavior."""

    today = date(2026, 12, 31)
    fragments = {"fix.md": parse_fragment("### Fixed\n\n- New fix.\n")}
    history = (
        "# Changelog\n\n## [Unreleased]\n\n### Changed\n\n"
        "- Existing note with\n  continuation.\n\n"
        "## [wiki-2026.11] - 2026-11-01\n\n- Old note.\n\n"
        "[wiki-2026.11]: https://example.com/old\n"
    )

    def test_invalid_fragments(self):
        """Reject malformed headings, empty entries and wrapped fragment bullets."""
        for content in ("", "- No category.", "### Unknown\n- Bad.",
                        "### Fixed\n- ", "### Fixed\n- A\n### Fixed\n- B",
                        "### Fixed\n- A\n  multiline"):
            with self.subTest(content=content), self.assertRaises(ValueError):
                parse_fragment(content)

    def test_filename_order_and_symlinks(self):
        """Read fragments deterministically and reject symlinks."""
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("b.md", "a.md"):
                (folder / name).write_text("### Fixed\n- Good.")
            (folder / "README.md").write_text("Not a fragment")
            self.assertEqual(list(read_fragments(folder)), ["a.md", "b.md"])
            (folder / "link.md").symlink_to(folder / "a.md")
            with self.assertRaises(ValueError):
                read_fragments(folder)

    def test_merge_preserves_wrapped_notes_and_history(self):
        """Retain legacy pending notes and exact published history."""
        merged = merge_fragments(self.history, self.fragments)
        self.assertIn("- Existing note with\n  continuation.", merged)
        self.assertIn("### Fixed\n\n- New fix.", merged)
        self.assertEqual(merged.split("## [wiki-2026.11]")[1],
                         self.history.split("## [wiki-2026.11]")[1])

    def test_wiki_release_and_retry_leaves_new_fragments_pending(self):
        """Consume fragments only on a new wiki release, not on archive retry."""
        updated, result, consumed = plan_wiki_release(
            self.history, self.fragments, ["wiki-2026.11"], self.today
        )
        self.assertEqual(result[0], "wiki-2026.12")
        self.assertEqual(consumed, ["fix.md"])
        self.assertIn("New fix.", result[1])
        retry = plan_wiki_release(updated, self.fragments, ["wiki-2026.11"], self.today)
        self.assertEqual(retry, (updated, result, []))

    def test_blog_once_per_month(self):
        """Leave additional blog fragments pending until the next month."""
        text = self.history.replace("wiki-", "blog-")
        updated, result, consumed = plan_blog_release(
            text, self.fragments, ["blog-2026.11"], self.today
        )
        self.assertEqual(result[0], "blog-2026.12")
        self.assertIn("New fix.", result[1])
        self.assertEqual(consumed, ["fix.md"])
        self.assertEqual(plan_blog_release(updated, self.fragments, [], self.today),
                         (updated, result, []))
        self.assertEqual(
            plan_blog_release(updated, self.fragments, ["blog-2026.12"], self.today),
            (updated, None, []),
        )
        _, january, consumed = plan_blog_release(
            updated, self.fragments, ["blog-2026.12"], date(2027, 1, 1)
        )
        self.assertEqual(january[0], "blog-2027.01")
        self.assertEqual(consumed, ["fix.md"])

    def test_empty_blog_force(self):
        """Fail a forced release with no pending notes."""
        text = "# Changelog\n\n## [Unreleased]\n"
        self.assertEqual(plan_blog_release(text, {}, [], self.today), (text, None, []))
        with self.assertRaises(ValueError):
            plan_blog_release(text, {}, [], self.today, force=True)


if __name__ == "__main__":
    unittest.main()
