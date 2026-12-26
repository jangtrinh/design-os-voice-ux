# Changelog (`design-os-voice-ux`)

All notable changes to `design-os-voice-ux` are documented in this file.

## [Unreleased]

### Fixed
- The skill now opens the handbook. Before, it named none of the chapters.
- The install steps for Codex, Gemini CLI, Antigravity and other agents now copy the handbook together with the skill. Reinstall to get it.
- `scripts/self_check.py` fails when a manifest, the skill, a chapter, a link or a lesson is missing or broken, and rejects unknown options.
- The lessons were missing parts that a player needs. Each of the 53 single-choice questions now lists four options, a wrong answer leads back to the question, every question has two hints, and every learn slide uses an interaction its widget supports. The self-check enforces this. There is still no player in the repository.
- The curriculum README promised four hint tiers. There are two, and it now says so.
- The capstone lesson fits its schema. It is now planned for 20 minutes instead of 30.
- The project page no longer promises a sub-500 ms target, an 80 ms rollback or ready-made acoustic test suites.

### Added
- A list of common questions in the README.

### Changed
- The README, manifests, `llms.txt` and cookbook describe what is in the repository: a 100-point rubric with 4 pillars and 6 gates instead of a "6-dimension" one, and documents instead of deterministic gates for state machines and latency.
- In Claude Code, the doctor command is `/design-os-voice-ux:doctor`. Plain `/doctor` runs Claude Code's own command.

## [1.0.0] - 2026-10-14

### Added
- Standardized **AI-Ready Repository Delivery Package** (`.claude-plugin`, `.codex-plugin`, `.agents/plugins`, `.factory-plugin`).
- Added `/doctor` diagnostic command (`commands/doctor.md`, `prompts/doctor.md`) and offline `scripts/self_check.py`.
- Added 12-Section Editorial `README.md`, `PRIVACY.md`, `docs/cookbook.md`, and 13-engine `DESIGN:OS` ecosystem cross-links.
