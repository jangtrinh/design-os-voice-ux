---
name: design-os-voice-ux
description: "Use when designing, reviewing or auditing a voice or conversational AI agent: turn-taking, barge-in, endpointing, latency budgets, fillers and earcons, error repair, persona and voice prompts, echo, jitter, telephony, healthcare, banking or in-car voice. Opens a handbook of 24 chapters and scores against a 100-point rubric with 6 hard-fail gates."
---

# DESIGN:OS Voice UX (`design-os-voice-ux`)

A handbook for voice agents. This file tells you which chapters to open; the answers are in the chapters, not here.

## Find the handbook

The handbook root is the folder that holds `01-MANIFEST.md`:

- `references/` beside this file, if the skill was copied by hand
- two folders up (`../../`), in a Claude Code plugin install or a clone

Paths below start at that root. If neither folder has `01-MANIFEST.md`, say that the handbook is missing and stop. Do not answer from memory.

## Open only what the request needs

| Request | Open |
| :--- | :--- |
| Audit or score a voice agent | `03-AUDIT-RUBRIC.md`, `02-AUDIT-BRIEF.md`, then the chapter behind each weak criterion |
| Release check | `06-checklists-and-heuristics/vui-design-checklist.md` |
| Barge-in, interruptions, turn-taking, state model | `02-interaction-patterns/turn-taking-and-barge-in.md` |
| Agent cuts people off or waits too long | `02-interaction-patterns/deep-acoustics/semantic-vad-endpointing.md` |
| Agent interrupts itself, echo | `02-interaction-patterns/deep-acoustics/aec-echo-control.md` |
| Latency budget, slow tool calls, fillers | `03-conversational-design-system/latency-budgets.md`, `02-interaction-patterns/audio-feedback-and-earcons.md` |
| Packet loss, jitter, mobile networks | `02-interaction-patterns/deep-acoustics/opus-jitter-resilience.md` |
| Microphones, noise, far-field capture | `01-foundations/microphone-snr-acoustic-front-end.md` |
| Misrecognition, re-prompts, handoff to a person | `02-interaction-patterns/error-recovery-and-repair.md` |
| Voice with a screen, long lists, tables | `02-interaction-patterns/multimodal-handshake.md` |
| Persona and tone | `03-conversational-design-system/persona-and-tone.md` |
| System prompts, slot filling, writing for the ear | `03-conversational-design-system/prompt-and-dialog-engineering.md` |
| Prosody, emotion, backchannels | `03-conversational-design-system/s2s-prosody-expression.md` |
| Healthcare | `03-conversational-design-system/verticals/healthcare-hipaa.md` |
| Banking, voice biometrics | `03-conversational-design-system/verticals/banking-voice-biometrics.md` |
| In-car voice | `03-conversational-design-system/verticals/automotive-infotainment.md` |
| Phone lines, SIP, IVR, keypad tones | `03-conversational-design-system/verticals/telephony-sip-ivr.md` |
| System architecture | `architectures/voice-reference-architectures.md` |
| Why voice differs from screens | `01-foundations/mental-models-and-affordance.md`, `01-foundations/conversational-psychology.md`, `01-foundations/vui-heuristics.md` |
| Compare products or open-source tools | `04-benchmarks-and-case-studies/industry-benchmarks.md`, `04-benchmarks-and-case-studies/open-source-repos-and-tools.md` |
| Cascaded pipeline or speech-to-speech, when not to use voice | `05-debate-and-tradeoffs/5-persona-debate.md` |
| Test plan, user testing, regression cases | `06-checklists-and-heuristics/usability-testing-protocol.md`, `test-vectors/audio-and-conversation-suites.yaml` |
| Measured quality scorecard | `benchmarks/voice-quality-scorecard.md` |
| Good and bad transcripts | `examples/good-vs-bad/transcripts-comparison.md` |
| Teaching voice UX | `curriculum/README.md` |

Use the terms defined in `CONTEXT.md`. For work in Vietnamese, look for the same path under `vi/` first; the newer chapters exist in English only.

## Audit

1. Read the agent's code, configuration, logs or transcripts before scoring.
2. Check the six hard-fail gates in `03-AUDIT-RUBRIC.md` first. One failed gate means not production ready, whatever the score. A gate without evidence is "not tested", not passed.
3. Score each criterion that has evidence: a file and line, a log, a recording or a transcript. List the others as "not tested" and leave them out of the score. Do not count them as zero.
4. Pillar 4 grades a set of design documents. If the project has none, its criteria are "not tested".
5. Report the gates, the points earned out of the points tested (for example "41 of 62 tested points") for each pillar and in total, what was not tested, and the fixes in order of impact. Name a maturity tier only when a gate failed, or when all six gates passed and all 100 points were tested.

## Design or specify

1. Open the chapters for the request and take states, targets and limits from them.
2. Name the document behind each number. Targets differ between documents: the rubric asks for under 400 ms in normal conversation, the quality scorecard for 750 ms or less at p90.
3. In a state model, give every state a way out, including barge-in during a tool call.

## What this skill cannot do

- It has no runnable state machine, latency meter or scoring program. You do the scoring, from the documents.
- `scripts/self_check.py` checks that this repository is complete. It says nothing about the user's voice agent, so never cite it as proof of an audit or a design.
- The test vectors are parameters in YAML. There are no audio files and no runner.

## When not to use

- Voice-note transcription with no live conversation
- Training speech recognition models
- Text-only chat
