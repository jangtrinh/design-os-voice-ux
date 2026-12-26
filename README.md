# DESIGN:OS Voice UX (`design-os-voice-ux`)

**A handbook for designing and auditing real-time voice AI agents: turn-taking and barge-in, a stage-by-stage latency budget, error repair, and a 100-point audit rubric with 6 hard-fail gates.**

It comes with an agent skill, so your coding agent opens the right chapter when you ask. It is documentation, not a voice library: there is no runnable state machine or latency meter here.

[Bản tiếng Việt](vi/README.md)

<p align="center">
  <img src="docs/images/cover.png" alt="DESIGN:OS Voice UX — 2:1 Axonometric Technical Architecture" width="840">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-PolyForm_Shield_1.0.0-202020?style=flat-square&labelColor=202020&color=444444" alt="PolyForm Shield 1.0.0 License"></a>
  <img src="https://img.shields.io/badge/Claude_Code_%C2%B7_Codex_%C2%B7_Gemini_%C2%B7_Antigravity-skill-202020?style=flat-square&labelColor=202020&color=444444" alt="Compatible agents">
  <a href="https://jangtrinh.github.io/design-os-voice-ux/"><img src="https://img.shields.io/badge/live_docs-GitHub_Pages-202020?style=flat-square&labelColor=202020&color=444444" alt="Live GitHub Pages"></a>
  <a href="https://buymeacoffee.com/jangtrinh"><img src="https://img.shields.io/badge/Buy_Me_a_Coffee-FFDD00?style=flat-square&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> · <a href="#what-it-makes">What it makes</a> · <a href="#installation">Install</a> · <a href="#how-it-works">How it works</a> · <a href="#commands--diagnostics">Commands</a> · <a href="#quality-bar--limitations">Limits</a>
</p>

---

## Why this exists

Many voice demos work in a quiet room, where the user speaks in full sentences and waits. They break in production, when people interrupt, pause mid-thought or wait on a slow tool call. This handbook collects the design rules and targets for those moments in one place, with a rubric to check an agent against them.

| Topic | Common failure | What the handbook gives you |
| :--- | :--- | :--- |
| **Turn-taking and barge-in** | The agent talks over the user | A state model for interruptions while listening, thinking, speaking and calling a tool, with a stop target under 100 ms |
| **Latency** | Seconds of silence before each reply | A budget for each stage, 350 ms in total |
| **Tool calls** | Dead air while an API runs | Three levels of fillers: short acknowledgement, spoken progress, quiet pulse |
| **Voice with a screen** | Long lists and tables read aloud | Rules for what moves to the screen |

---

## Quickstart

### 1. Install the plugin

**In Claude Code:**

```text
/plugin marketplace add jangtrinh/design-os-voice-ux
/plugin install design-os-voice-ux@design-os-voice-ux
```

For Codex, Gemini CLI, Antigravity and other agents, see [Installation](#installation).

### 2. Ask in plain English

Open your project in your coding agent and describe what you need:

> "Audit our WebRTC voice agent against the 100-point Voice UX rubric. Check the six hard-fail gates first."

> "Design a full-duplex barge-in state model with echo guards that stops speech in under 100 ms."

> "Write a tool-call latency plan for a voice banking agent whose API calls take 800 to 2500 ms."

### 3. Or read it yourself

Start with the [audit rubric](03-AUDIT-RUBRIC.md) or the [list of the 26 core documents](01-MANIFEST.md).

---

## What it makes

| You get | What it is | What it is not |
| :--- | :--- | :--- |
| **[Audit rubric](03-AUDIT-RUBRIC.md)** | 100 points over 4 pillars, plus 6 hard-fail gates. You or your agent score it from evidence | A program that scores for you |
| **[Interruption state model](02-interaction-patterns/turn-taking-and-barge-in.md)** | A state diagram and a table of what to do in each state | Code you can run |
| **[Latency budget](03-conversational-design-system/latency-budgets.md)** | 4 stages that add up to 350 ms, with a way to reach each | A measurement of your agent |
| **[Quality scorecard](benchmarks/voice-quality-scorecard.md)** | Targets in 6 layers, for teams that already measure word error rate, latency and task completion | The same scale as the audit rubric |
| **[Test cases](test-vectors/audio-and-conversation-suites.yaml)** | 9 cases in YAML, 4 for sound conditions and 5 for conversation | Audio files or a test runner |
| **[Curriculum](curriculum/README.md)** | 14 lessons written as YAML, with schemas | A lesson player |

### The handbook

| Part | Chapters |
| :--- | :--- |
| **1. Foundations** | [Mental models](01-foundations/mental-models-and-affordance.md) · [Conversational psychology](01-foundations/conversational-psychology.md) · [Heuristics](01-foundations/vui-heuristics.md) · [Microphones and noise](01-foundations/microphone-snr-acoustic-front-end.md) |
| **2. Interaction patterns** | [Turn-taking and barge-in](02-interaction-patterns/turn-taking-and-barge-in.md) · [Error recovery](02-interaction-patterns/error-recovery-and-repair.md) · [Earcons](02-interaction-patterns/audio-feedback-and-earcons.md) · [Voice with a screen](02-interaction-patterns/multimodal-handshake.md) · [Echo control](02-interaction-patterns/deep-acoustics/aec-echo-control.md) · [Opus and jitter](02-interaction-patterns/deep-acoustics/opus-jitter-resilience.md) · [Semantic endpointing](02-interaction-patterns/deep-acoustics/semantic-vad-endpointing.md) |
| **3. Design system** | [Persona and tone](03-conversational-design-system/persona-and-tone.md) · [Prompts and dialog](03-conversational-design-system/prompt-and-dialog-engineering.md) · [Latency budgets](03-conversational-design-system/latency-budgets.md) · [Prosody](03-conversational-design-system/s2s-prosody-expression.md) |
| **Industries** | [Healthcare](03-conversational-design-system/verticals/healthcare-hipaa.md) · [Banking](03-conversational-design-system/verticals/banking-voice-biometrics.md) · [In-car](03-conversational-design-system/verticals/automotive-infotainment.md) · [Telephony](03-conversational-design-system/verticals/telephony-sip-ivr.md) |
| **4. Benchmarks** | [Products compared](04-benchmarks-and-case-studies/industry-benchmarks.md) · [Open-source tools](04-benchmarks-and-case-studies/open-source-repos-and-tools.md) |
| **5. Trade-offs** | [Five-persona debate](05-debate-and-tradeoffs/5-persona-debate.md) |
| **6. Checks** | [25-item launch checklist](06-checklists-and-heuristics/vui-design-checklist.md) · [Usability testing](06-checklists-and-heuristics/usability-testing-protocol.md) |
| **Evidence** | [Good and bad transcripts](examples/good-vs-bad/transcripts-comparison.md) · [Reference architectures](architectures/voice-reference-architectures.md) |
| **Reference** | [Glossary](CONTEXT.md) · [Audit brief](02-AUDIT-BRIEF.md) · [Audit report of this handbook](04-AUDIT-REPORT.md) |

---

## Installation

Every option installs the skill together with the handbook it opens.

### Claude Code

Run these two commands inside Claude Code:

```text
/plugin marketplace add jangtrinh/design-os-voice-ux
/plugin install design-os-voice-ux@design-os-voice-ux
```

### Codex, Gemini CLI, Antigravity and other agents

Change `SKILL_DIR` in the first line to the folder your agent reads, then run the block:

| Agent | `SKILL_DIR` |
| :--- | :--- |
| Codex | `$HOME/.codex/skills/design-os-voice-ux` |
| Gemini CLI, Google Antigravity | `$HOME/.gemini/skills/design-os-voice-ux` |
| OpenCode, Cursor, Windsurf and others that read `~/.agents` | `$HOME/.agents/skills/design-os-voice-ux` |

```bash
(SKILL_DIR="$HOME/.codex/skills/design-os-voice-ux"
SRC=$(mktemp -d) && trap 'rm -rf "$SRC"' EXIT &&
git clone --depth 1 https://github.com/jangtrinh/design-os-voice-ux.git "$SRC" &&
mkdir -p "$SKILL_DIR/references" &&
cp -R "$SRC"/0* "$SRC"/{CONTEXT.md,architectures,benchmarks,curriculum,examples,test-vectors,vi} "$SKILL_DIR/references/" &&
cp "$SRC/skills/design-os-voice-ux/SKILL.md" "$SKILL_DIR/" &&
ls "$SKILL_DIR/SKILL.md" "$SKILL_DIR/references/01-MANIFEST.md")
```

The install worked if the block prints two file paths. It copies under 1 MB of text and leaves out the 20 MB of illustrations, so pictures do not show in the copied chapters.

<details>
<summary>Check or uninstall</summary>

**Check:** in Claude Code, run `/design-os-voice-ux:doctor`. Plain `/doctor` is Claude Code's own command. In a clone, run `python3 scripts/self_check.py`.

**Uninstall from Claude Code:**

```bash
claude plugin uninstall design-os-voice-ux@design-os-voice-ux
```

```bash
claude plugin marketplace remove design-os-voice-ux
```

**Uninstall a copied skill:** delete the folder you set as `SKILL_DIR`.

</details>

---

## Usage & Prompt Cookbook

Once installed, the skill activates when a request is about voice or conversational agents. Copy ready-made prompts from [`docs/cookbook.md`](docs/cookbook.md).

---

## Commands & Diagnostics

| Command | Where | What it does |
| :--- | :--- | :--- |
| `/design-os-voice-ux:doctor` | Claude Code | Checks that the plugin and its handbook are installed completely. Changes nothing |
| `python3 scripts/self_check.py` | A clone, or CI | Checks this repository's manifests, skill, links and lessons, offline |

Neither command looks at your voice agent.

---

## How it works

1. **You ask.** Your agent matches the request to the skill's description.
2. **The skill points.** `SKILL.md` maps the request to one or two chapters.
3. **The agent reads those chapters** and answers from them. It names the document behind each target.

### What loads when

| File | Loaded when |
| :--- | :--- |
| `skills/design-os-voice-ux/SKILL.md` | A request is about voice or conversational agents. Under 100 lines |
| A chapter of the handbook | The request needs that chapter |
| `commands/doctor.md` | You run the doctor command |
| `llms.txt` | A search engine or another tool indexes the project |

---

## File structure

```text
design-os-voice-ux/
├── 01-MANIFEST.md                  # List of the 26 core documents
├── 02-AUDIT-BRIEF.md               # Scope and failure modes of the audit
├── 03-AUDIT-RUBRIC.md              # 100 points, 4 pillars, 6 hard-fail gates
├── 04-AUDIT-REPORT.md              # The rubric applied to this handbook
├── CONTEXT.md                      # Glossary
├── 01-foundations/ … 06-checklists-and-heuristics/   # 24 chapters
├── architectures/ benchmarks/ examples/ test-vectors/
├── curriculum/                     # 14 lessons in YAML, with schemas
├── vi/                             # Vietnamese translation of 15 chapters
├── skills/design-os-voice-ux/      # The agent skill
├── commands/ prompts/              # The doctor command
├── scripts/self_check.py           # Repository check
├── tests/                          # Tests of that check
├── docs/                           # Project page and cookbook
└── .claude-plugin/ .codex-plugin/ .agents/ .factory-plugin/   # Host manifests
```

---

## Quality bar & Limitations

### It's working if...

- `python3 scripts/self_check.py` prints `ok: design-os-voice-ux self-check passed (design-os-voice-ux)` and exits `0`.
- Your agent opens a chapter of the handbook before it answers, and names it.
- An audit lists evidence for each score, and says what was not tested.

### Known limits

- Targets differ between documents. The rubric asks for under 400 ms in normal conversation; the scorecard asks for 750 ms or less at p90. Pick one before you start.
- The Vietnamese translation covers 15 of the 24 chapters.
- The lessons need a player and widgets that are not in this repository.

### When not to use

- Asynchronous voice-note transcription apps where real-time conversational turn-taking is not required.
- Training raw acoustic speech-to-text (ASR) neural network weights from scratch.
- Purely text-based chat interfaces with no audio/speech modality.

---

## FAQ

**Is this a voice library?**
No. It is documentation with an agent skill. It gives you design rules, targets and a rubric, and there is no voice code to run.

**How does it compare with hosted voice platforms?**
A hosted platform runs your calls. This handbook runs nothing: it helps you design and audit an agent built on any platform.

**Does it measure or score my agent?**
No. You or your coding agent score it from evidence such as recordings, logs and transcripts, with the [audit rubric](03-AUDIT-RUBRIC.md).

**Does it send any data?**
No. The repository is documents and one offline Python check, and neither sends anything. See [`PRIVACY.md`](PRIVACY.md).

**Can I use it in commercial work?**
Yes, including paid client work. You may not resell it or offer a product that competes with it. See the [license](LICENSE).

---

## DESIGN:OS Ecosystem

`design-os-voice-ux` is one of the 13 source-available engines in the **`DESIGN:OS`** ecosystem:

| Engine | Live Docs | Repository | Layer |
| :--- | :--- | :--- | :--- |
| **DESIGN:OS CLI** | [jangtrinh.github.io/design-os](https://jangtrinh.github.io/design-os/) | [`jangtrinh/design-os`](https://github.com/jangtrinh/design-os) | `cli` |
| **Knowledge Builder** | [jangtrinh.github.io/design-os-knowledge-builder](https://jangtrinh.github.io/design-os-knowledge-builder/) | [`jangtrinh/design-os-knowledge-builder`](https://github.com/jangtrinh/design-os-knowledge-builder) | `compiler` |
| **Figma Plugin & CLI** | [jangtrinh.github.io/design-os-figma-plugin](https://jangtrinh.github.io/design-os-figma-plugin/) | [`jangtrinh/design-os-figma-plugin`](https://github.com/jangtrinh/design-os-figma-plugin) | `plugin` |
| **SVG Animation Engine** | [jangtrinh.github.io/design-os-svg-animation](https://jangtrinh.github.io/design-os-svg-animation/) | [`jangtrinh/design-os-svg-animation`](https://github.com/jangtrinh/design-os-svg-animation) | `engine` |
| **3D Blender Agent** | [jangtrinh.github.io/design-os-3d-blender](https://jangtrinh.github.io/design-os-3d-blender/) | [`jangtrinh/design-os-3d-blender`](https://github.com/jangtrinh/design-os-3d-blender) | `3d / cad` |
| **OPAH ONE Drone** | [jangtrinh.github.io/design-os-drone-showcase](https://jangtrinh.github.io/design-os-drone-showcase/) | [`jangtrinh/design-os-drone-showcase`](https://github.com/jangtrinh/design-os-drone-showcase) | `hardware` |
| **GitHub Pages Engine** | [jangtrinh.github.io/design-os-github-page](https://jangtrinh.github.io/design-os-github-page/) | [`jangtrinh/design-os-github-page`](https://github.com/jangtrinh/design-os-github-page) | `pages` |
| **Apple Design OS** | [jangtrinh.github.io/design-os-apple](https://jangtrinh.github.io/design-os-apple/) | [`jangtrinh/design-os-apple`](https://github.com/jangtrinh/design-os-apple) | `swiftui` |
| **Agent Teacher** | [jangtrinh.github.io/design-os-pedagogy](https://jangtrinh.github.io/design-os-pedagogy/) | [`jangtrinh/design-os-pedagogy`](https://github.com/jangtrinh/design-os-pedagogy) | `pedagogy` |
| **Origami CAD** | [jangtrinh.github.io/design-os-origami](https://jangtrinh.github.io/design-os-origami/) | [`jangtrinh/design-os-origami`](https://github.com/jangtrinh/design-os-origami) | `packaging` |
| **Voice UX Architecture** | [jangtrinh.github.io/design-os-voice-ux](https://jangtrinh.github.io/design-os-voice-ux/) | [`jangtrinh/design-os-voice-ux`](https://github.com/jangtrinh/design-os-voice-ux) | `voice-ai` |
| **Code2Flow** | [jangtrinh.github.io/design-os-code2flow](https://jangtrinh.github.io/design-os-code2flow/) | [`jangtrinh/design-os-code2flow`](https://github.com/jangtrinh/design-os-code2flow) | `ast / audit` |
| **Generative UI** | [jangtrinh.github.io/design-os-generative-ui](https://jangtrinh.github.io/design-os-generative-ui/) | [`jangtrinh/design-os-generative-ui`](https://github.com/jangtrinh/design-os-generative-ui) | `runtime` |

---

## Author

Built by [Jang Trịnh](https://www.jang.work/?utm_source=github&utm_medium=readme&utm_campaign=design-os-voice-ux). More projects, case studies and writing at [jang.work](https://www.jang.work/?utm_source=github&utm_medium=readme&utm_campaign=design-os-voice-ux).

---

## Contributing, Governance & License

- **Contributing**: See [`CONTRIBUTING.md`](CONTRIBUTING.md) for pull request guidelines and verification gates (`python3 scripts/self_check.py`).
- **Code of Conduct**: Governed by [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
- **Security & Privacy**: Zero telemetry — see [`SECURITY.md`](SECURITY.md) and [`PRIVACY.md`](PRIVACY.md).
- **Changelog & LLM Index**: Track releases in [`CHANGELOG.md`](CHANGELOG.md) and machine-readable index in [`llms.txt`](llms.txt).
- **License**: [PolyForm Shield 1.0.0](LICENSE) © [Jang Trinh](https://github.com/jangtrinh). Free to use and modify, including for paid client work; you may not resell it or build a competing product from it.

---

If `design-os-voice-ux` saves you time, a star on GitHub helps other engineers and AI agents find it.

<p align="left">
  <a href="https://buymeacoffee.com/jangtrinh">
    <img src="https://img.shields.io/badge/Buy_Me_a_Coffee-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee">
  </a>
</p>
