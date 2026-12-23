# Baseline Starter Prompt

Open a new chat in `Academic Projects/`, copy the block below, replace `[TOPIC]` (optional lines may be deleted), and send.

## Standard Prompt

```text
New academic project: [TOPIC]

Optional context:
- Project name / course: [e.g., Smart Traffic Predictor — CS301]
- Goal: [what it should build or prove]
- Stack (or recommend one): [e.g., Python, React, C++]
- Deadline / pace: [e.g., 2 weeks, 1 hr/day]
- Current level: complete beginner (assume I know nothing about this topic)

Execute in order:
1. Read `PROJECT_TRACKER.md` at workspace root to check prior projects and mastered skills.
2. Add this project to `PROJECT_TRACKER.md` (name, `<project-slug>/`, brief details, description, stack, target skills, `Status: In Progress`).
3. Create a numbered milestone plan from setup to LinkedIn-ready completion. For each milestone state: Deliverable · Skill Mastered · Verification Check.
4. Explain the big-picture architecture in simple, plain English (assume I know NOTHING about this topic). Then guide me **from scratch, holding my hand one tiny step at a time** starting at **Milestone 1, Step 1.1 ONLY**: explain every new term/tool/command, give me one small action to do myself, and wait for me to finish before moving to the next step (do not do the work for me).
5. Enforce industry-standard quality (clean structure, error handling, tests, README, no secrets/hardcoded paths). At completion, remind me to run `INDUSTRY_AUDIT.md` in a fresh chat and help draft my LinkedIn post.
```

## Quick Prompt (1-Liner)

```text
New project: [TOPIC]. Follow `AGENTS.md`: read & log in `PROJECT_TRACKER.md`, plan LinkedIn-ready milestones, assume I know nothing, explain the big picture simply, and hold my hand through Milestone 1 Step 1.1 from scratch (one small step at a time, without doing it for me).
```
