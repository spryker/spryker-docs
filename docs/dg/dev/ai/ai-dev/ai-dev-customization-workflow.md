---
title: Customization Workflow
description: Turn a feature idea into a working, reviewed Spryker feature on a committed branch — driven by the spryker-customization orchestrator
last_updated: Dec 14, 2026
label: early-access
keywords: ai, ai-dev, claude, claude code, spryker-customization, workflow, prd, customization, automation, cypress
template: concept-topic-template
related:
  - title: Workflows, Skills, and Agents
    link: docs/dg/dev/ai/ai-dev/ai-dev-workflows-skills-and-agents.html
  - title: Bugfix Workflow
    link: docs/dg/dev/ai/ai-dev/ai-dev-bugfix-workflow.html
  - title: Installation
    link: docs/dg/dev/ai/ai-dev/ai-dev-installation.html
---

## Availability

The `spryker-customization` skill ships with the `spryker-ai-dev-sdk` plugin. Version 0.6.4 of `spryker-sdk/ai-dev`, which ships plugin version 0.4.0, adds the conditional Cypress end-to-end phase described on this page.

To update the plugin, run `/plugin` in Claude Code and update `spryker-ai-dev-sdk` from the `spryker-plugins-official` marketplace to the latest version. In GitHub Copilot, run `copilot plugin update spryker-ai-dev-sdk@spryker-plugins-official`. For installation instructions, see [Installation](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html).

## What the skill does

`spryker-customization` is the AI Dev SDK's orchestrator skill. It takes a feature idea and walks it to a working, committed branch in your Spryker project by delegating focused work to the SDK's other skills and agents.

You describe what you want in one sentence. From there, `spryker-customization` invokes the right specialist at each step — for example, `spryker-feature-expert` to research which Spryker primitives apply, `product-requirement-document` to write the spec, `spryker-refresher` to run the post-change commands, `spryker-verifier` to check the feature against the running app. It stops at a commit gate where you approve the diff before it is saved to git.

You do not write code during the run. You make three decisions: what quality bar you want, whether the plan looks right, and whether the final diff goes in.

For the full flow, the design decisions, and the known limits, see the [`spryker-customization` README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-customization/README.md) in the plugin repository.

## Workflow at a glance

![AI Dev SDK customization workflow](https://spryker.s3.eu-central-1.amazonaws.com/docs/dg/dev/ai-dev/customization-v2.png)

Each phase delegates to specific skills (pale yellow) and agents (deep amber) — for example, the `spryker-feature-expert` agent researches the relevant Spryker domain during planning, and the `spryker-verifier` agent drives the running storefront and back office to confirm the feature actually works.

## What you get at the end

- A new branch (`ai-customize/<slug>`) with the feature implemented
- Code in your project layer only — your vendor directory is never edited
- A clean refresh — caches, transfers, and frontend builds are all up to date
- Per-criterion verification results with real evidence from the running app — what passed, what did not, why
- An implementation report that the skill builds from the run log and checks against it before the commit question (plugin version 0.11.0 or later)
- A code-review report against the final diff (when you switch on the code review phase)
- Tests (when you pick the MVP bar)
- Cypress end-to-end coverage for the feature (when you pick the MVP bar)
- The commit waits for your approval; nothing is pushed

If you wanted a product requirement document too, the skill can produce one — by delegating to `product-requirement-document` — as a reusable document under `resources/plan/PRD/` before the build starts.

## Choose your output: PoC or production

You pick one of two bars at the start. The skill asks once and shapes the rest of the run accordingly.

**PoC** — the fastest path to a feature that works. The orchestrator collapses the implementation into the minimum number of classes, lets values be hardcoded where convenient, sticks to a single locale, and skips test generation. Pick this for demos, sales conversations, and quick experiments.

**MVP** — production-grade output. The orchestrator uses Spryker's canonical extension chain (plugin stacks, factory expanders, dependency injection, project-layer transfer and schema XML), covers every configured locale, adds ACL where the feature touches the back office, and writes tests for non-trivial logic. Pick this for code you intend to ship.

Both bars produce a visually integrated feature — new UI elements reuse the project's atomic design components, never raw HTML pasted onto a styled page.

## Cypress end-to-end coverage

Once every acceptance criterion is verified green and any visual sign-offs are done, the workflow runs a Cypress phase. It delegates to the `cypress-tests` skill, which decides what the feature needs against your project's existing suite:

- **Fix** a spec the feature broke
- **Improve** assertions that would have missed the change
- **Add** a new spec for the feature

The phase then runs the affected specs and the project's quality gate rather than the whole suite.

The phase is on by default for the MVP bar and off for PoC, and you can switch it either way at the start. It runs only when the feature is visible on an end-to-end surface and your project has a Cypress suite. A skip is always reported with its reason, never silent.

The phase deliberately runs last, after the self-correction loop has converged, so no spec is written against an implementation still in flux. If a spec goes red because the feature is wrong rather than the test, that is treated as a missed acceptance criterion and feeds back into the self-correction loop.

## Demo preset

When the [Demo Preparation Wizard](/docs/dg/dev/ai/ai-dev/ai-dev-demo-prep-wizard.html) hands over a requirement that the preparer confirmed as "a small working version", the skill runs with the demo preset (plugin version 0.7.0 or later):

- The quality bar is PoC, with the full visual fit.
- The skill asks no Step 0 questions and creates the branch without asking.
- The skill asks nothing during the run; at each choice it takes the recommended option and logs it.
- The visual sign-off waits for the final review of the Demo Preparation Wizard.

## Where you decide

The skill runs autonomously between three decision points where it pauses for you:

1. **Before planning** — you pick PoC or MVP, and which optional phases run (tests, demo screenshots, etc.).
2. **Before any code is written** — the orchestrator presents the acceptance criteria, the list of files it intends to edit, and one consolidated round of clarifying questions. Nothing touches the disk until you confirm.
3. **Before the commit** — the skill lists the changed files, unstaged, with the implementation report, and asks whether to stage and commit them. You approve, refuse, or adjust. On approval, it stages only the listed files and makes one commit with the acceptance criteria in the message. Branches stay local; pushing is your call.

If verification fails on an acceptance criterion and the skill cannot fix it after a few tries, it surfaces what was attempted and asks you how to proceed rather than silently giving up.

## Verdicts and run log

Each acceptance criterion gets one verdict from the `spryker-verifier` agent — PASS, FAIL, or BLOCKED — with its evidence (plugin version 0.11.0 or later). The feature counts as checked only when every criterion is PASS. A script records every step, every self-correction attempt, and every verdict in `.ai-dev/spryker-customization/<feature-slug>/run.log`, and each decision that the skill made without asking in `decisions.md` in the same folder. The implementation report is built from these files, not from memory, and names the path of the run log, so you can audit the commit decision.

## Requirements

- A running Spryker project (Docker SDK up) with the [AI Dev SDK](/docs/dg/dev/ai/ai-dev/ai-dev.html) installed
- An AI tool with the SDK's skills loaded — either through the plugin in Claude Code or GitHub Copilot CLI, or via `ai-dev:setup` for another supported tool. See [Installation](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html).
