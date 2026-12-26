---
description: Check that DESIGN:OS Voice UX is installed completely, including the handbook its skill opens
allowed-tools: Bash, Read, Glob
---

# Check the `design-os-voice-ux` installation

Read only. Do **not** modify, create or delete any file.

## Steps

1. **Find the installed copies.** Check each place and skip the ones that do not exist:
   - Claude Code plugin: `${CLAUDE_PLUGIN_ROOT}`. If that is not a folder path, run `claude plugin list --json` and use the `installPath` of `design-os-voice-ux`
   - Codex: `~/.codex/skills/design-os-voice-ux/`
   - Gemini CLI and Antigravity: `~/.gemini/skills/design-os-voice-ux/`
   - Other agents: `~/.agents/skills/design-os-voice-ux/`
   - A clone of the repository
2. **Plugin or clone:** run the self-check from its root folder and quote every `FAIL` line.
   ```bash
   python3 scripts/self_check.py
   ```
3. **Copied skill:** confirm that `SKILL.md` and `references/01-MANIFEST.md` both exist. Without `references/`, the skill has no handbook to open; tell the user to repeat the install steps in the README.
4. **Report a short table:** place, complete or not, and what is missing. If nothing is installed, say so.
