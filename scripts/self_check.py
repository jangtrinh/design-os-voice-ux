#!/usr/bin/env python3
"""Check that this repository is complete: manifests, skill, handbook, links and lessons.

It reads files, writes nothing and never opens the network. It reads YAML as text,
so it finds missing, extra or reordered slides but not every YAML mistake. It says
nothing about the quality of a voice agent: score that with 03-AUDIT-RUBRIC.md.

Exit codes: 0 nothing is broken, 1 something is broken, 2 wrong command line.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SLUG = "design-os-voice-ux"

PLUGINS = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".factory-plugin/plugin.json")
MARKETPLACES = (
    ".claude-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
    ".factory-plugin/marketplace.json",
)
SKILL = f"skills/{SLUG}/SKILL.md"
REQUIRED_FILES = (
    "README.md",
    "LICENSE",
    "PRIVACY.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "CHANGELOG.md",
    "CONTEXT.md",
    "01-MANIFEST.md",
    "02-AUDIT-BRIEF.md",
    "03-AUDIT-RUBRIC.md",
    "04-AUDIT-REPORT.md",
    "curriculum/schemas/curriculum.schema.json",
    "test-vectors/audio-and-conversation-suites.yaml",
    SKILL,
)
DOCUMENT_FOLDERS = (
    "01-foundations",
    "02-interaction-patterns",
    "03-conversational-design-system",
    "04-benchmarks-and-case-studies",
    "05-debate-and-tradeoffs",
    "06-checklists-and-heuristics",
    "architectures",
    "benchmarks",
    "commands",
    "curriculum",
    "docs",
    "examples",
    "prompts",
    "skills",
    "vi",
)
MIRRORS = (("commands/doctor.md", "prompts/doctor.md"), ("llms.txt", "docs/llms.txt"))
SLIDES = ["l1", "l2", "l3", "l4", "t1", "t2", "t3", "t4"]
HINT_TIERS = ["1", "2"]
ANSWERED_IN_THE_WIDGET = ("region_select", "slider_tune")
NOT_LINKS = (
    r"(?ms)^[ \t>]*(`{3,}|~{3,})[^`\n]*\n.*?^[ \t>]*\1[`~]*[ \t]*$",
    r"(?s)<!--.*?-->",
    r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)",
)
LINKS = (
    r"\]\(\s*<([^>\n]+)>",
    r"\]\(\s*((?:[^()\s<]|\([^()\s]*\))+)",
    r"(?m)^ {0,3}\[(?!\^)[^\]\n]+\]:\s*<([^>\n]+)>",
    r"(?m)^ {0,3}\[(?!\^)[^\]\n]+\]:\s*([^\s<]\S*)",
    r"(?i)(?<![\w-])(?:href|src)\s*=\s*\"([^\"\n]+)\"",
    r"(?i)(?<![\w-])(?:href|src)\s*=\s*'([^'\n]+)'",
)


def scalar(raw: str) -> str:
    """A one-line YAML value without its comment and quotes."""
    value = re.sub(r"(^|\s)#.*", "", raw).strip()
    return value[1:-1] if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'" else value


def items(text: str) -> list[str]:
    """The entries of a YAML list, each with its dash blanked so that fields() can read it."""
    first = re.search(r"(?m)^( *)- ", text)
    if not first:
        return []
    indent = first.group(1)
    return [f"{indent} {entry}" for entry in re.split(rf"(?m)^{indent}-(?= )", text)[1:]]


def fields(text: str) -> dict[str, str]:
    """The outermost keys of a YAML block, each with its one-line value or the lines nested under it."""
    first = re.search(r"(?m)^( *)[^\s#]", text)
    if not first:
        return {}
    indent = first.group(1)
    found = re.findall(rf"(?m)^{indent}([\w-]+):(.*)\n((?:(?:{indent}[ -].*|[ \t]*)\n)*)", text + "\n")
    return {key: nested if nested.strip() else scalar(value) for key, value, nested in found}


class Checker:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.issues: list[str] = []
        self.listings: dict[Path, set[str]] = {}

    def fail(self, message: str) -> None:
        if message not in self.issues:
            self.issues.append(message)

    def read(self, rel: str) -> str:
        """The text of a file that must exist and hold something; "" after reporting a problem."""
        path = self.root / rel
        if not path.is_file():
            self.fail(f"missing file: {rel}")
            return ""
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            self.fail(f"cannot read {rel} as UTF-8 text: {exc}")
            return ""
        if not text.strip():
            self.fail(f"empty file: {rel}")
        return text

    def read_object(self, rel: str) -> dict:
        text = self.read(rel)
        if not text.strip():
            return {}
        try:
            data = json.loads(text)
        except ValueError as exc:
            self.fail(f"invalid JSON in {rel}: {exc}")
            return {}
        if not isinstance(data, dict) or not data:
            self.fail(f"{rel} must hold a JSON object with content")
            return {}
        return data

    def exists(self, target: Path) -> bool:
        """True for a path inside the repository, spelled with the letter case GitHub needs."""
        target = Path(os.path.normpath(target))
        if target != self.root and self.root not in target.parents:
            return False
        folder = self.root
        for part in target.relative_to(self.root).parts:
            if folder not in self.listings:
                self.listings[folder] = set(os.listdir(folder)) if folder.is_dir() else set()
            if part not in self.listings[folder]:
                return False
            folder = folder / part
        return target.exists()

    def check_plugins(self) -> None:
        versions: dict[str, str] = {}
        for rel in PLUGINS:
            data = self.read_object(rel)
            if not data:
                continue
            if data.get("name") != SLUG:
                self.fail(f"{rel}: name is {data.get('name')!r}, expected {SLUG!r}")
            for key in ("description", "version", "license"):
                if not isinstance(data.get(key), str) or not data[key].strip():
                    self.fail(f"{rel}: {key} is missing")
            versions[rel] = str(data.get("version"))
            interface = data.get("interface")
            logo = interface.get("logo") if isinstance(interface, dict) else None
            for key, value, inside, wanted in (
                ("skills", data.get("skills"), f"{SLUG}/SKILL.md", f"a folder that holds {SLUG}/SKILL.md"),
                ("interface.logo", logo, "", "a file in the repository"),
            ):
                path = self.root / str(value) / inside
                if value is not None and not (isinstance(value, str) and self.exists(path) and path.is_file()):
                    self.fail(f"{rel}: {key} points to {value!r}, which is not {wanted}")
        released = re.search(r"^## \[(\d+\.\d+\.\d+)\]", self.read("CHANGELOG.md"), re.M)
        if released:
            versions["CHANGELOG.md"] = released.group(1)
        else:
            self.fail("CHANGELOG.md has no released version heading such as '## [1.0.0]'")
        if len(set(versions.values())) > 1:
            self.fail("versions differ: " + ", ".join(f"{rel} {version}" for rel, version in versions.items()))

    def check_marketplaces(self) -> None:
        for rel in MARKETPLACES:
            data = self.read_object(rel)
            if not data:
                continue
            entries = data.get("plugins")
            entry = entries[0] if isinstance(entries, list) and len(entries) == 1 else None
            if data.get("name") != SLUG or not isinstance(entry, dict) or entry.get("name") != SLUG:
                self.fail(f"{rel}: the marketplace and its single plugin must both be named {SLUG!r}")
                continue
            source = entry.get("source")
            path = source.get("path") if isinstance(source, dict) else source
            if not isinstance(path, str) or not path or not self.exists(self.root / path / "skills" / SLUG / "SKILL.md"):
                self.fail(f"{rel}: source {path!r} does not lead to {SKILL}")

    def check_skills(self) -> None:
        for path in sorted((self.root / "skills").glob("*/SKILL.md")):
            rel = path.relative_to(self.root).as_posix()
            text = self.read(rel)
            if not text.strip():
                continue
            match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
            if not match:
                self.fail(f"{rel}: no frontmatter between '---' lines at the top")
                continue
            fields = dict(re.findall(r"^(\w[\w-]*):\s*(.*?)\s*$", match.group(1), re.M))
            if fields.get("name", "").strip("\"'") != path.parent.name:
                self.fail(f"{rel}: name must match its folder {path.parent.name!r}")
            if not fields.get("description", "").strip("\"' "):
                self.fail(f"{rel}: description is missing")
            if not match.group(2).strip():
                self.fail(f"{rel}: nothing after the frontmatter")
            for name in re.findall(r"`([\w./-]+\.(?:md|yaml|py|txt))`", match.group(2)):
                if not self.exists(self.root / name):
                    self.fail(f"{rel}: names {name}, which is not in the repository")

    def check_skill_covers_handbook(self) -> None:
        skill = self.read(SKILL)
        ignore = self.root / ".gitignore"
        local = ignore.read_text(encoding="utf-8").splitlines() if ignore.is_file() else []
        for path in sorted(self.root.glob("0[1-9]-*/**/*.md")):
            chapter = path.relative_to(self.root).as_posix()
            if chapter.split("/")[0] + "/" not in local and f"`{chapter}`" not in skill:
                self.fail(f"{SKILL} never mentions {chapter}, so no agent will open it")

    def check_documents(self) -> None:
        paths = sorted(self.root.glob("*.md"))
        for folder in DOCUMENT_FOLDERS:
            found = sorted((self.root / folder).rglob("*.md"))
            if not found:
                self.fail(f"no documents in {folder}/")
            paths += found
        for path in paths:
            rel = path.relative_to(self.root).as_posix()
            text = self.read(rel)
            for pattern in NOT_LINKS:
                text = re.sub(pattern, "", text)
            for link in [link for pattern in LINKS for link in re.findall(pattern, text)]:
                target = unquote(link.split("#")[0].split("?")[0])
                if not target or re.match(r"[a-z][a-z0-9+.-]*:|//|\{", target, re.I):
                    continue
                base = self.root if target.startswith("/") else path.parent
                if not self.exists(base / target.lstrip("/")):
                    self.fail(f"dead link in {rel}: {link}")

    def check_curriculum(self) -> None:
        for path in sorted((self.root / "curriculum/schemas").glob("*.json")):
            self.read_object(path.relative_to(self.root).as_posix())
        schema = json.dumps(self.read_object("curriculum/schemas/lesson.schema.json"))
        minutes = re.search(r'"estimated_minutes": \{[^{}]*"minimum": (\d+), "maximum": (\d+)', schema)
        verbs = re.search(r'"verb": \{[^{}]*"enum": \[([^\]]*)\]', schema)
        if not minutes or not verbs:
            self.fail("curriculum/schemas/lesson.schema.json must limit estimated_minutes and the objective verbs")
            return
        shortest, longest = map(int, minutes.groups())
        index = self.read("curriculum/curriculum.yaml")
        registry = self.read("curriculum/widgets/widget-registry.yaml")
        files = r"^\s*(?:source|lesson_schema|widget_registry|telemetry_schema):\s*[\"']?([^\s\"'#]+)"
        listed = {f"curriculum/{name}" for name in re.findall(files, index, re.M)}
        lengths = {
            f"curriculum/{lesson.get('source', '')}": lesson.get("duration_minutes", "")
            for module in items(fields(index).get("modules", ""))
            for lesson in map(fields, items(fields(module).get("lessons", "")))
        }
        widgets = {
            widget.get("id", ""): re.findall(r"[\w-]+", widget.get("supported_interactions", ""))
            for widget in map(fields, items(fields(registry).get("widgets", "")))
        }
        allowed = re.search(r'"widget": \{[^{}]*"enum": \[([^\]]*)\]', schema)
        if set(widgets) != set(re.findall(r'"([^"]+)"', allowed.group(1) if allowed else "")):
            self.fail(
                "curriculum/schemas/lesson.schema.json must allow exactly the widgets in the registry: "
                + ", ".join(sorted(widgets))
            )
        lessons = {p.relative_to(self.root).as_posix() for p in (self.root / "curriculum/lessons").rglob("*.yaml")}
        if not lessons:
            self.fail("no lessons in curriculum/lessons/")
        for rel in sorted(lessons - listed):
            self.fail(f"{rel} is not listed in curriculum/curriculum.yaml")
        for rel in sorted(listed):
            text = self.read(rel)
            if rel not in lessons or not text.strip():
                continue
            lesson = fields(re.sub(r"(?m)^\s*#.*\n", "", text))
            about = fields(lesson.get("lesson", ""))
            length = about.get("estimated_minutes", "")
            if not (length.isdigit() and shortest <= int(length) <= longest):
                self.fail(f"{rel}: estimated_minutes is {length!r}, expected {shortest} to {longest}")
            if lengths.get(rel) != length:
                self.fail(f"curriculum/curriculum.yaml: duration_minutes of {rel} is {lengths.get(rel)}, expected {length}")
            for verb in [fields(goal).get("verb", "") for goal in items(about.get("objectives", ""))] or [""]:
                if f'"{verb}"' not in verbs.group(1):
                    self.fail(f"{rel}: objective verb {verb!r} is not one of {verbs.group(1)}")
            slides = [fields(slide) for slide in items(lesson.get("slides", ""))]
            found = [slide.get("id", "") for slide in slides]
            if found != SLIDES:
                self.fail(f"{rel}: slides are {found}, expected {SLIDES}")
            for slide in slides:
                self.check_slide(f"{rel} {slide.get('id', '')}", slide, widgets)
            transitions = items(fields(lesson.get("player_state_machine", "")).get("transitions", ""))
            steps = [dict(re.findall(r"(\w+): *[\"']?([\w-]+)", re.sub(r"\s#.*", "", step))) for step in transitions]
            if not any((step.get("from"), step.get("to")) == ("feedback_incorrect", "active") for step in steps):
                self.fail(f"{rel}: a wrong answer must lead back from feedback_incorrect to active")

    def check_slide(self, where: str, slide: dict[str, str], widgets: dict[str, list[str]]) -> None:
        widget = fields(slide.get("visual", "")).get("widget", "")
        if widget not in widgets:
            self.fail(f"{where}: widget {widget!r} is not in curriculum/widgets/widget-registry.yaml")
            return
        if slide.get("phase") != "test":
            interaction = fields(slide.get("interaction", "")).get("type", "")
            if interaction not in widgets[widget]:
                self.fail(f"{where}: {widget} does not support the interaction {interaction!r}")
            return
        assessment = fields(slide.get("assessment", ""))
        hints = [fields(hint) for hint in items(assessment.get("hints", ""))]
        tiers = [hint.get("tier", "") for hint in hints if hint.get("text")]
        if tiers != HINT_TIERS:
            self.fail(f"{where}: hints with a text have tiers {tiers}, expected {HINT_TIERS}")
        if assessment.get("type") in ANSWERED_IN_THE_WIDGET:
            return
        options = [fields(option) for option in items(assessment.get("options", ""))]
        choices = [option.get("id", "") for option in options if option.get("text")]
        if len(options) < 3 or len(set(choices)) != len(options):
            self.fail(f"{where}: needs at least 3 options, each with its own id and a text, found {choices}")
        if assessment.get("answer") not in choices:
            self.fail(f"{where}: the answer {assessment.get('answer')!r} is not one of the options {choices}")

    def run(self) -> list[str]:
        for rel in REQUIRED_FILES:
            self.read(rel)
        if "PolyForm Shield License 1.0.0" not in self.read("LICENSE"):
            self.fail("LICENSE is not the PolyForm Shield License 1.0.0")
        for original, copy in MIRRORS:
            if self.read(original) != self.read(copy):
                self.fail(f"{copy} must be an exact copy of {original}")
        self.check_plugins()
        self.check_marketplaces()
        self.check_skills()
        self.check_skill_covers_handbook()
        self.check_documents()
        self.check_curriculum()
        return self.issues


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    ).parse_args(argv)
    issues = Checker(ROOT).run()
    for issue in issues:
        print(f"FAIL: {issue}", file=sys.stderr)
    if issues:
        return 1
    print(f"ok: {SLUG} self-check passed ({SLUG})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
