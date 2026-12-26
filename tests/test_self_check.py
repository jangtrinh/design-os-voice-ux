"""Break a copy of the repository in one way at a time; self_check.py must name the break."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = "skills/design-os-voice-ux/SKILL.md"
LESSON = "curriculum/lessons/m03/m03-l02.yaml"
IGNORED = [line.rstrip("/") for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines() if line.endswith("/")]


class SelfCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns(".git", "assets", "__pycache__", *IGNORED))
        (self.repo / "assets").mkdir()
        os.symlink(ROOT / "assets" / "images", self.repo / "assets" / "images")
        shutil.copytree(ROOT / "docs" / "assets", self.repo / "docs" / "assets")

    def run_check(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(self.repo / "scripts/self_check.py"), *args],
            capture_output=True, text=True, cwd=tempfile.gettempdir(),
        )

    def edit(self, rel, old, new):
        path = self.repo / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, f"the test needs {old!r} in {rel}")
        path.write_text(text.replace(old, new), encoding="utf-8")

    def edit_json(self, rel, **changes):
        path = self.repo / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(changes)
        path.write_text(json.dumps(data), encoding="utf-8")

    def assert_red(self, *expected):
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        for text in expected:
            self.assertIn(text, result.stderr)

    def test_untouched_repository_passes_with_the_line_the_readme_quotes(self):
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertIn(f"`{result.stdout.strip()}`", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_missing_plugin_manifests(self):
        for rel in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".factory-plugin/plugin.json"):
            with self.subTest(rel):
                path = self.repo / rel
                text = path.read_text(encoding="utf-8")
                path.unlink()
                self.assert_red(rel)
                path.write_text(text, encoding="utf-8")

    def test_broken_or_empty_manifests(self):
        for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".codex-plugin/plugin.json",
                    ".factory-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
            path = self.repo / rel
            text = path.read_text(encoding="utf-8")
            for broken in ("{", "{}", "[]", "null"):
                with self.subTest(rel=rel, content=broken):
                    path.write_text(broken, encoding="utf-8")
                    self.assert_red(rel)
            path.write_text(text, encoding="utf-8")

    def test_one_host_on_another_version(self):
        self.edit_json(".codex-plugin/plugin.json", version="9.9.9")
        self.assert_red("9.9.9")

    def test_manifests_behind_the_changelog(self):
        self.edit("CHANGELOG.md", "## [1.0.0]", "## [1.1.0] - 2026-12-26\n\n- Later.\n\n## [1.0.0]")
        self.assert_red("1.1.0")

    def test_marketplace_that_points_nowhere(self):
        self.edit(".claude-plugin/marketplace.json", '"source": "./"', '"source": "./nowhere"')
        self.assert_red(".claude-plugin/marketplace.json", "./nowhere")

    def test_marketplace_that_leaves_the_repository(self):
        self.edit(".agents/plugins/marketplace.json", '"path": "./"', '"path": "../"')
        self.assert_red(".agents/plugins/marketplace.json", "../")

    def test_marketplace_with_an_empty_source(self):
        self.edit(".claude-plugin/marketplace.json", '"source": "./"', '"source": ""')
        self.assert_red(".claude-plugin/marketplace.json")

    def test_codex_paths_of_the_wrong_kind(self):
        self.edit(".codex-plugin/plugin.json", "./skills/", "./README.md")
        self.edit(".codex-plugin/plugin.json", "./docs/images/cover.png", "./docs")
        self.assert_red("skills points to './README.md'", "interface.logo points to './docs'")
        self.edit(".codex-plugin/plugin.json", '"skills": "./README.md"', '"skills": ""')
        self.assert_red("skills points to ''")

    def test_codex_skills_folder_and_logo(self):
        self.edit(".codex-plugin/plugin.json", "./skills/", "./skilz/")
        self.edit(".codex-plugin/plugin.json", "cover.png", "gone.png")
        self.assert_red("./skilz/", "gone.png")

    def test_empty_skill(self):
        (self.repo / SKILL).write_text("", encoding="utf-8")
        self.assert_red(SKILL)

    def test_skill_without_frontmatter(self):
        path = self.repo / SKILL
        path.write_text(path.read_text(encoding="utf-8").split("---", 2)[2], encoding="utf-8")
        self.assert_red(SKILL, "frontmatter")

    def test_skill_name_differs_from_its_folder(self):
        (self.repo / "skills/design-os-voice-ux").rename(self.repo / "skills/other")
        self.assert_red("skills/design-os-voice-ux/SKILL.md", "skills/other/SKILL.md")

    def test_chapter_the_skill_never_mentions(self):
        shutil.copy(self.repo / "CONTEXT.md", self.repo / "01-foundations/new-chapter.md")
        self.assert_red(SKILL, "01-foundations/new-chapter.md")

    def test_chapter_the_skill_names_only_in_translation(self):
        self.edit(SKILL, "`01-foundations/vui-heuristics.md`", "`vi/01-foundations/vui-heuristics.md`")
        self.assert_red(SKILL, "never mentions 01-foundations/vui-heuristics.md")

    def test_local_folder_git_ignores(self):
        (self.repo / "07-interactive-pedagogy").mkdir()
        (self.repo / "07-interactive-pedagogy/draft.md").write_text("[x](gone.md)\n", encoding="utf-8")
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_deleted_handbook(self):
        for path in self.repo.glob("0*"):
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        self.assert_red("01-MANIFEST.md")

    def test_deleted_or_empty_chapter(self):
        chapter = self.repo / "02-interaction-patterns/deep-acoustics/aec-echo-control.md"
        chapter.write_text("", encoding="utf-8")
        self.assert_red("aec-echo-control.md")
        chapter.unlink()
        self.assert_red("aec-echo-control.md")

    def test_dead_link_and_wrong_letter_case(self):
        self.edit("README.md", "(docs/cookbook.md)", "(docs/nope.md)")
        self.assert_red("README.md", "docs/nope.md")
        self.edit("README.md", "(docs/nope.md)", "(docs/Cookbook.md)")
        self.assert_red("README.md", "docs/Cookbook.md")

    def test_dead_link_beside_code_spans(self):
        with (self.repo / "CONTEXT.md").open("a", encoding="utf-8") as handle:
            handle.write("\nSee [`one`](README.md), then [`two`](gone.md) and `[example](not-a-link.md)`.\n")
        self.assert_red("dead link in CONTEXT.md: gone.md")
        self.assertNotIn("not-a-link.md", self.run_check().stderr)

    def test_dead_links_in_every_notation(self):
        os.symlink("nowhere", self.repo / "broken.md")
        with (self.repo / "CONTEXT.md").open("a", encoding="utf-8") as handle:
            handle.write(
                "\nSee [a][guide], [b]( gone-b.md), [c](/gone-c.md), [d](broken.md).\n\n[guide]: gone-a.md\n"
                "<a href='gone-e.md'>e</a> <img SRC = \"gone-f.png\">\n"
            )
        self.assert_red("gone-a.md", "gone-b.md", "/gone-c.md", "broken.md", "gone-e.md", "gone-f.png")

    def test_dead_link_after_backticks_on_one_line(self):
        with (self.repo / "CONTEXT.md").open("a", encoding="utf-8") as handle:
            handle.write("\n```inline```\n\n[a](gone.md)\n\n```\n[b](example-only.md)\n```\n")
        self.assert_red("gone.md")
        self.assertNotIn("example-only.md", self.run_check().stderr)

    def test_links_markdown_allows(self):
        for name in ("two words (draft).md", "guide's.md"):
            (self.repo / "docs" / name).write_text("# Page\n", encoding="utf-8")
        with (self.repo / "docs/cookbook.md").open("a", encoding="utf-8") as handle:
            handle.write(
                "\n[a](<two words (draft).md>) [b](two%20words%20(draft).md) [c](../README.md \"Title\")\n"
                "[d](#audit) [e](mailto:a@example.com) [f](../01-foundations/) [g] [n]\n"
                "\n[g]: ../CONTEXT.md\n[n]: <two words (draft).md>\n"
                "<a href=\"guide's.md\" data-src='placeholder'>o</a>\n"
                "\n~~~md\n[h](example-only.md)\n~~~\n<!-- [i](old.md) -->\n"
                "[j](/01-MANIFEST.md) ``[k](example-only.md)`` [^1]\n\n[^1]: note\n"
                "\n````md\n```bash\n[l](example-only.md)\n```\n[m](example-only.md)\n````\n"
            )
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_deleted_lesson(self):
        (self.repo / LESSON).unlink()
        self.assert_red("m03-l02.yaml")

    def test_lesson_nobody_lists(self):
        shutil.copy(self.repo / LESSON, self.repo / "curriculum/lessons/m03/m03-l09.yaml")
        self.assert_red("m03-l09.yaml")

    def test_lesson_slides_missing_or_out_of_order(self):
        path = self.repo / LESSON
        text = path.read_text(encoding="utf-8")
        path.write_text(": [", encoding="utf-8")
        self.assert_red("m03-l02.yaml")
        path.write_text(text.replace("- id: t4\n", "- id: t3\n"), encoding="utf-8")
        self.assert_red("m03-l02.yaml")

    def test_lesson_with_a_ninth_slide(self):
        self.edit(LESSON, "  - id: t4\n", "  - id: bonus\n    phase: test\n  - id: t4\n")
        self.assert_red("m03-l02.yaml: slides are", "bonus")

    def test_lesson_values_are_compared_whole(self):
        text = (self.repo / LESSON).read_text(encoding="utf-8")
        for old, new in (
            ("widget: waveform-endpointing", 'widget: ""'),
            ("widget: waveform-endpointing", "widget: waveform-endpointing.v2"),
            ("widget: waveform-endpointing", 'widget: "waveform-endpointing typo"'),
            ("  - id: l1\n", '  - id: "l1 extra"\n'),
            ("  - id: t4\n", '  - id: ""\n  - id: t4\n'),
        ):
            with self.subTest(new):
                (self.repo / LESSON).write_text(text, encoding="utf-8")
                self.edit(LESSON, old, new)
                self.assert_red("m03-l02.yaml")

    def test_slide_asks_for_something_its_widget_cannot_do(self):
        text = (self.repo / LESSON).read_text(encoding="utf-8")
        for old, new in (
            ("type: trigger-interruption", "type: drag-threshold"),
            ("type: trigger-interruption", "type: trigger-interruption-twice"),
            ("type: trigger-interruption", 'type: ""'),
            ("    interaction:\n      type: trigger-interruption\n", "    interaction:\n"),
        ):
            with self.subTest(new):
                (self.repo / LESSON).write_text(text, encoding="utf-8")
                self.edit(LESSON, old, new)
                self.assert_red("m03-l02.yaml l1: barge-in-simulator does not support")

    def test_lesson_outside_the_limits_of_its_schema(self):
        text = (self.repo / LESSON).read_text(encoding="utf-8")
        for old, new, expected in (
            ("estimated_minutes: 12", "estimated_minutes: 30", "estimated_minutes is '30', expected 3 to 20"),
            ("estimated_minutes: 12", "estimated_minutes: soon", "estimated_minutes is 'soon'"),
            ("estimated_minutes: 12", "estimated_minutes: 11", "duration_minutes of " + LESSON),
            ("verb: explain", "verb: architect", "objective verb 'architect'"),
            ("verb: explain", "verb: tun", "objective verb 'tun'"),
            ("verb: explain", 'verb: ""', "objective verb ''"),
            ("verb: explain", "verb: 'explain\", \"apply'", "objective verb"),
            ("  objectives:\n", "  goals:\n", "objective verb ''"),
        ):
            with self.subTest(new):
                (self.repo / LESSON).write_text(text, encoding="utf-8")
                self.edit(LESSON, old, new)
                self.assert_red("m03-l02.yaml", expected)

    def test_question_without_both_hints(self):
        text = (self.repo / LESSON).read_text(encoding="utf-8")
        second = re.search(r"        - id: h2\n(?: {10}.*\n)+", text).group()
        for old, new in (
            (second, ""),
            (second, second + second.replace("h2", "h3").replace("tier: 2", "tier: 3")),
            ("          tier: 2\n", "          tier: 1\n"),
            (re.search(r" {10}text: .*Target is .*\n", text).group(), '          text: ""\n'),
            ("      hints:\n", "      tips:\n"),
            (second, second + second.replace("h2", "h3").replace("text: ", "text: null # ")),
        ):
            with self.subTest(new):
                (self.repo / LESSON).write_text(text, encoding="utf-8")
                self.edit(LESSON, old, new)
                self.assert_red("m03-l02.yaml t1: hints with a text have tiers")

    def test_question_the_learner_cannot_answer(self):
        text = (self.repo / LESSON).read_text(encoding="utf-8")
        options = re.search(r"      options:\n((?: {8}- id: .*\n {10}text: .*\n)+)", text)
        listed = options.group(1).splitlines(keepends=True)
        right = next(line for line in listed if "sub_100ms" in line)
        wrong = next(line for line in listed if "id:" in line and line != right)
        for old, new, expected in (
            (options.group(), "", "needs at least 3 options"),
            (options.group(), "      options: []\n", "needs at least 3 options"),
            (options.group(1), "".join(listed[-4:]), "needs at least 3 options"),
            (wrong, right, "each with its own id"),
            (listed[1], '          text: ""\n', "each with its own id and a text"),
            (listed[1], "          text: null\n", "each with its own id and a text"),
            (wrong, '        - id: ""\n', "each with its own id and a text"),
            ("      options:\n", "      options: |\n", "needs at least 3 options"),
            (options.group(1), "        list:\n" + re.sub("(?m)^", "  ", options.group(1)), "needs at least 3 options"),
            (right, right.replace("sub_100ms", "sub_100ms_or_so"), "the answer 'sub_100ms' is not one of"),
            ('      answer: "sub_100ms"\n', "", "the answer None is not one of"),
        ):
            with self.subTest(new):
                (self.repo / LESSON).write_text(text, encoding="utf-8")
                self.edit(LESSON, old, new)
                self.assert_red("m03-l02.yaml t1: ", expected)

    def test_question_of_an_unknown_type(self):
        self.edit(LESSON, "type: single_choice", "type: single-choice")
        self.assert_red("m03-l02.yaml t1: question type 'single-choice' is not one of")

    def test_question_types_that_need_no_options(self):
        lesson = (self.repo / LESSON).read_text(encoding="utf-8")
        options = re.search(r"      options:\n(?: {8}.*\n)+", lesson).group()
        self.edit(LESSON, "type: single_choice\n" + options, "type: reorder\n")
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_slide_in_the_wrong_phase(self):
        for slide, right, wrong in (("l1", "learn", "test"), ("t1", "test", "learn")):
            with self.subTest(slide):
                self.edit(LESSON, f"- id: {slide}\n    phase: {right}", f"- id: {slide}\n    phase: {wrong}")
                self.assert_red(f"m03-l02.yaml {slide}: phase is {wrong!r}, expected {right!r}")

    def test_wrong_answer_that_cannot_be_retried(self):
        text = (self.repo / LESSON).read_text(encoding="utf-8")
        retry = "    - { from: feedback_incorrect, event: RETRY, to: active }\n"
        for new in (
            "",
            "    #" + retry.lstrip(),
            retry.replace("_incorrect", "_correct"),
            retry.replace("active", "completed"),
            retry.replace("active }", "completed }  # was to: active"),
        ):
            with self.subTest(new):
                (self.repo / LESSON).write_text(text, encoding="utf-8")
                self.edit(LESSON, retry, new)
                self.assert_red("m03-l02.yaml: a wrong answer must lead back")

    def test_lesson_slides_may_start_at_the_margin(self):
        path = self.repo / LESSON
        head, rest = path.read_text(encoding="utf-8").split("slides:\n", 1)
        slides, tail = re.match(r"((?:(?: [^\n]*)?\n)*)(.*)", rest, re.S).groups()
        self.assertTrue(tail.startswith("player_state_machine:\n  initial:"))
        path.write_text(head + "slides:\n\n" + re.sub(r"(?m)^  ", "", slides) + tail, encoding="utf-8")
        self.assertIn("\n- id: t4\n", path.read_text(encoding="utf-8"))
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_lesson_yaml_may_quote_and_comment(self):
        self.edit(LESSON, "  - id: l1\n", '  - id: "l1"  # first\n')
        self.edit(LESSON, "widget: barge-in-simulator", "widget: 'barge-in-simulator'  # stops speech")
        self.edit(LESSON, '"sub_100ms"', '"case #1"  # the "short" one')
        self.edit(LESSON, "from: feedback_incorrect, event: RETRY, to: active", "from: 'feedback_incorrect', event: RETRY, to: \"active\"")
        for rel in ("curriculum/curriculum.yaml", "curriculum/widgets/widget-registry.yaml"):
            path = self.repo / rel
            path.write_text(re.sub(r"(?m)^(?= *- id:)", "# next\n", path.read_text(encoding="utf-8")), encoding="utf-8")
        result = self.run_check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_deleted_index_schema(self):
        (self.repo / "curriculum/schemas/curriculum.schema.json").unlink()
        self.assert_red("curriculum.schema.json")

    def test_widget_known_to_only_one_of_registry_and_schema(self):
        self.edit("curriculum/widgets/widget-registry.yaml", "- id: latency-waterfall", "- id: latency-chart")
        self.assert_red("lesson.schema.json", "latency-chart")

    def test_broken_schema(self):
        for name in ("lesson.schema.json", "curriculum.schema.json"):
            with self.subTest(name):
                (self.repo / "curriculum/schemas" / name).write_text("{", encoding="utf-8")
                self.assert_red(name)

    def test_mirrored_files_drift(self):
        for rel in ("prompts/doctor.md", "docs/llms.txt"):
            with self.subTest(rel):
                path = self.repo / rel
                text = path.read_text(encoding="utf-8")
                path.write_text(text + "extra\n", encoding="utf-8")
                self.assert_red(rel)
                path.write_text(text, encoding="utf-8")

    def test_license_replaced(self):
        (self.repo / "LICENSE").write_text("MIT License\n", encoding="utf-8")
        self.assert_red("LICENSE")

    def test_file_that_is_not_text(self):
        (self.repo / "CONTEXT.md").write_bytes(b"\xff\xfe\x00broken")
        self.assert_red("CONTEXT.md")

    def run_install_block(self, fetch):
        """Run the README block in an empty home, with `fetch` in place of the download."""
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        block = next(b for b in re.findall(r"```bash\n(.*?)```", readme, re.S) if "SKILL_DIR=" in b)
        script = re.sub(r"git clone \S+ \S+ \S+ \"\$SRC\"", lambda _: fetch, block)
        self.assertNotEqual(script, block)
        home = Path(tempfile.mkdtemp(dir=self.repo.parent, prefix="home with space "))
        downloads = Path(tempfile.mkdtemp(dir=self.repo.parent))
        env = {**os.environ, "HOME": str(home), "REPO": str(self.repo), "TMPDIR": str(downloads)}
        result = subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True)
        self.assertEqual(list(downloads.iterdir()), [], "the block must remove its download")
        return home, result

    def test_failed_install_says_so_and_leaves_no_skill(self):
        for fetch in ("false", 'mkdir -p "$SRC/skills" && cp -R "$REPO/skills/." "$SRC/skills"'):
            with self.subTest(fetch):
                home, result = self.run_install_block(fetch)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(list(home.rglob("SKILL.md")), [])

    def test_readme_install_block_brings_every_file_the_skill_names(self):
        home, result = self.run_install_block('cp -R "$REPO/." "$SRC"')
        self.assertEqual(result.returncode, 0, result.stderr)
        [skill] = home.rglob("SKILL.md")
        names = re.findall(r"`([\w./-]+\.(?:md|yaml))`", skill.read_text(encoding="utf-8"))
        self.assertGreater(len(names), 20)
        self.assertEqual([n for n in names if not (skill.parent / "references" / n).is_file()], [])

    def test_numbers_in_the_readme_match_the_files(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        manifest = (ROOT / "01-MANIFEST.md").read_text(encoding="utf-8")
        vectors = (ROOT / "test-vectors/audio-and-conversation-suites.yaml").read_text(encoding="utf-8")
        checklist = (ROOT / "06-checklists-and-heuristics/vui-design-checklist.md").read_text(encoding="utf-8")
        facts = {
            "26 core documents": len(re.findall(r"^\| \*\*[A-Z]+\d+\*\*", manifest, re.M)),
            "24 chapters": len([p for p in ROOT.glob("0[1-9]-*/**/*.md") if p.relative_to(ROOT).parts[0] not in IGNORED]),
            "14 lessons": len(list(ROOT.glob("curriculum/lessons/*/*.yaml"))),
            "translation of 15 chapters": len(list(ROOT.glob("vi/0[1-9]-*/**/*.md"))),
            "9 cases in YAML": len(re.findall(r"^  - id: (?:ACOU|CONV)", vectors, re.M)),
            "25-item launch checklist": len(re.findall(r"^- \[ \]", checklist, re.M)),
        }
        budget = (ROOT / "03-conversational-design-system/latency-budgets.md").read_text(encoding="utf-8")
        table = budget.split("## 4. Latency Budget Breakdown")[1].split("## 5.")[0]
        stages = [int(ms) for ms in re.findall(r"\| (\d+)ms \|", table)]
        facts["4 stages"] = len(stages)
        facts["350 ms, with a way to reach each"] = sum(stages)
        for claim, count in facts.items():
            with self.subTest(claim):
                self.assertIn(claim, readme)
                self.assertEqual(int(re.search(r"\d+", claim).group()), count)

    def test_command_line(self):
        self.assertEqual(self.run_check("--help").returncode, 0)
        self.assertIn("usage", self.run_check("--help").stdout)
        self.assertEqual(self.run_check("--nonsense").returncode, 2)


if __name__ == "__main__":
    unittest.main()
