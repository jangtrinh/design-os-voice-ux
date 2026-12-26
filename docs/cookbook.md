# `design-os-voice-ux` prompt cookbook

Prompts to copy into your coding agent once the skill is installed. The skill opens the chapter each one needs.

## Audit

> "Audit our WebRTC voice agent against the 100-point Voice UX rubric. Check the six hard-fail gates first."

> "Go through the 25-item launch checklist for our voice agent. For each item, show the evidence or write 'not tested'."

## Design

> "Design a full-duplex barge-in state model with echo guards that stops speech in under 100 ms."

> "Our agent hears its own voice on laptop speakers and interrupts itself. Find the likely causes and fixes."

## Specify

> "Write a tool-call latency plan for a voice banking agent whose API calls take 800 to 2500 ms."

> "Write re-prompts for a booking agent for the first, second and third time it does not understand the caller."

## Check the repository

In a clone, this checks that the manifests, skill, links and lessons are complete. It does not look at your voice agent.

```bash
python3 scripts/self_check.py
```
