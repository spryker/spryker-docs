---
title: Workflows, Skills, and Agents
description: Reference of the workflows, skills, and agents shipped with the AI Dev SDK
last_updated: Dec 22, 2026
keywords: ai, ai-dev, claude, claude code, windsurf, copilot, workflows, wizards, skills, agents, subagents, spryker
template: concept-topic-template
redirect_from:
  - /docs/dg/dev/ai/ai-dev/ai-dev-skills-and-agents
  - /docs/dg/dev/ai/ai-dev/ai-dev-sdk-setup
  - /docs/sdk/dev/ai-dev-sdk/
  - /docs/sdk/dev/ai-dev-sdk/ai-dev-sdk
  - /docs/sdk/dev/ai-dev-sdk/ai-dev-sdk.html
  - /docs/sdk/dev/ai-dev-sdk/install-the-ai-dev-sdk.html
  - /docs/dg/dev/guidelines/testing-guidelines/what-static-analysis-proves.html
---

## Overview

The AI Dev SDK ships eight ready-made workflows, more than 30 skills, and six agents that codify common Spryker practice — from turning a demoshop clone into a customer project and preparing a customer demo,
to building features, installing Spryker features, fixing bugs, and upgrading releases.
Instead of teaching your AI assistant Spryker's conventions prompt by prompt, you install workflows that already know them.

The skills and agents reach your project in two ways:

- **Via the `ai-dev:setup` console command** — copies the skills and agents into your project's AI-tool directories (`.claude/skills/` + `.claude/agents/`, `.windsurf/skills/` + `.windsurf/agents/`, and so on) 
- for every AI tool listed under [Generated files per AI tool](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html#generated-files-per-ai-tool). Codex CLI has no agents directory, so agents are skipped for that tool.
- **Via the `spryker-ai-dev-sdk` plugin** — for Claude Code and GitHub Copilot CLI users, the plugin installs the same skills and agents through the `spryker-plugins-official` marketplace, no console command required. Both coding agents install the same plugin. See [Installation](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html).

Both delivery paths read from the same source files — the plugin just packages them for marketplace installation.

**What is the difference between a skill and an agent?**

- **Skills** load into the active chat on demand. Use them when you want the assistant to follow a specific workflow (write a product requirement document, refresh caches, run QA).
- **Agents** are isolated sub-conversations the assistant delegates to. Use them when you want focused, single-purpose work done in its own context window (verify a behavior, diagnose a failure).

You do not need to remember the names — the assistant picks the right skill or agent from your prompt. The tables below explain what each one does so you know what to expect.

## Available workflows and wizards

Eight shipped workflows cover the work most projects need on day one, so you get value before you write anything of your own. Each has its own page, listed under this one in the sidebar:

<div class="width-100">

| Workflow | Skill | What it does |
|----------|-------|--------------|
| [Project Starter Wizard](/docs/dg/dev/ai/ai-dev/ai-dev-project-starter-wizard.html) | `project-starter-wizard` | Turns a fresh demoshop clone into your project |
| [Demo Preparation Wizard](/docs/dg/dev/ai/ai-dev/ai-dev-demo-prep-wizard.html) | `demo-prep-wizard` | Prepares a customer demo from the briefing to a handover report for the presenter |
| [Customization Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-customization-workflow.html) | `spryker-customization` | Builds a feature from a product requirement document to a committed branch |
| [Bugfix Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-bugfix-workflow.html) | `spryker-bugfix` | Drives a bug to a validated, QA-accepted fix |
| [Feature Install Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-feature-install-workflow.html) | `spryker-feature-install` | Installs a Spryker feature into an existing project, covered by tests and with proven release steps |
| [Upgrade Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-upgrade-workflow.html) | `spryker-upgrade` | Upgrades a customized project to a newer Spryker release |
| [Profiler Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-profiler-workflow.html) | `spryker-profiler` | Reads the Spryker WebProfiler as hard performance numbers |
| [Architecture Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-architecture-workflow.html) | `architecture-prep` | Turns project discovery into a filled `architecture/` folder |

</div>

All but the Profiler Workflow are orchestrators: they own a full workflow and delegate each stage to the specialist skills and agents listed below. Alongside them, `product-requirement-document` turns a feature idea into a research-grounded spec, and `technical-specification` turns that spec into a technical design, so you can go from idea to specification to implementation without leaving your assistant.

## Composable by design

![composable-skills](https://spryker.s3.eu-central-1.amazonaws.com/docs/dg/dev/ai-dev/skills-v2.png)

Each skill covers one stage of work and nothing more — research a feature, seed test data, run static validation, drive the running app, capture screenshots. Nothing is bundled into a single monolithic assistant, so you compose the stages into whatever long-running workflow your team actually runs.

This is how the orchestrator skills themselves are built. `spryker-bugfix` does not reimplement testing or validation — it calls `codecept-functional`, `static-validation`, `code-review`, and `spryker-qa-coverage` in sequence, and delegates isolated work to the agents. Your own workflows compose the same building blocks the same way.

**Adapt the shipped workflows to your process.** The orchestrators are a baseline, not a prescription. Every team runs a different process — different review gates, different definition of done, different tracker. Because the stages are separate, you can reorder them, skip the ones you do not need, or drop your own stage in between. Ask for the workflow you want in your own words and the assistant assembles it from the installed skills.

**Use the shipped skills as a template for your own.** Every skill is plain Markdown with frontmatter, and every one ships a README documenting its flow, design decisions, and limits — linked in the **Reference** column of the tables below. Read the skill closest to what you need, then write your own the same way: your team's release checklist, your onboarding walkthrough, your project-specific conventions. The result is AI-assisted development shaped by how your team works rather than by a fixed set of commands.

## How to invoke

In most cases you do not need to call a skill or agent by name. Describe what you want — *"build this feature"*, *"verify the new fee shows on the cart"*, *"write a product requirement document for..."* — and the assistant matches your wording to the right skill or agent from the set installed in your project.

If you want to invoke one explicitly:

- **Plugin (Claude Code and GitHub Copilot CLI)** — every skill is also available as a slash command, shown in the **Command** column below. Type the command (for example `/spryker-ai-dev-sdk:spryker-customization`) and the skill loads into the current chat.
- **Other AI tools** — invocation follows the tool's own convention for skills and agents. In Cursor, Windsurf, GitHub Copilot in an IDE, OpenCode, and Codex CLI, the skills and agents land in the tool-specific directories (`.cursor/`, `.windsurf/`, etc.) and are picked up automatically by your assistant. [Generated files per AI tool](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html#generated-files-per-ai-tool) lists the output paths per tool.
- **Agents (subagents)** are not invoked by the user directly — they are spawned by the assistant or by a parent skill when the work calls for an isolated context. You can suggest one by name in your prompt (*"use the spryker-verifier to..."*), but the assistant decides when to spawn. On a plugin install, the agent name carries the plugin prefix: `spryker-ai-dev-sdk:spryker-verifier` in Claude Code, `spryker-ai-dev-sdk/spryker-verifier` in GitHub Copilot.

## Skills

Skills are delivered through `ai-dev:setup` (all supported AI tools) or the plugin (Claude Code and GitHub Copilot CLI).

Every skill ships a README in its own directory in the plugin repository, covering its full flow, design decisions, and known limits. The **Reference** column links to it — use it when the summary here is not enough.

### Orchestrator skills

These skills own a full workflow and delegate each stage to the specialist skills and agents below. Each has its own page.

<div class="width-100">

| Skill | Command | Purpose | Benefits | Reference |
|-------|---------|---------|----------|---------|
| [`project-starter-wizard`](/docs/dg/dev/ai/ai-dev/ai-dev-project-starter-wizard.html) | `/spryker-ai-dev-sdk:project-starter-wizard` | Turn a fresh clone of a demoshop into the customer's project | One developer interview up front, then nine orchestrated steps to a verified running shop; a resumable state file survives interruptions | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/project-starter-wizard/README.md) |
| [`demo-prep-wizard`](/docs/dg/dev/ai/ai-dev/ai-dev-demo-prep-wizard.html) | `/spryker-ai-dev-sdk:demo-prep-wizard` | Prepare a customer demo on a demoshop clone: intake, requirements, design reference, harvest, build, check, and handover report | The preparer confirms the scope once and answers all questions in one sitting; every demo point is checked in the browser; the handover report has one row per requirement of the brief, with its status | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/demo-prep-wizard/README.md) |
| [`spryker-customization`](/docs/dg/dev/ai/ai-dev/ai-dev-customization-workflow.html) | `/spryker-ai-dev-sdk:spryker-customization` | Walk a product requirement document or set of acceptance criteria through to a committed branch | One workflow drives the full build; quality bar (PoC or MVP) chosen up-front; never auto-commits | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-customization/README.md) |
| [`spryker-bugfix`](/docs/dg/dev/ai/ai-dev/ai-dev-bugfix-workflow.html) | `/spryker-ai-dev-sdk:spryker-bugfix` | Drive a bug from an optional tracker ticket or a plain description through to a committed, validated, QA-accepted fix | Orchestrates reproduce, root cause, minimal fix, functional test, static validation, review, QA, and final verification; a shared attempt budget loops back on any failed gate; Autonomous mode adds a pushed draft PR with a remote CI watch loop | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-bugfix/README.md) |
| [`architecture-prep`](/docs/dg/dev/ai/ai-dev/ai-dev-architecture-workflow.html) | `/spryker-architecture:architecture-prep` | Turn project discovery into a filled `architecture/` folder of arc42 sections and C4 diagrams | Progressive questionnaire that asks only what the project's shape requires; mines documents you already have before asking; writes what the answers support and names the rest as owned gaps | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-architecture/skills/architecture-prep/README.md) |
| [`spryker-feature-install`](/docs/dg/dev/ai/ai-dev/ai-dev-feature-install-workflow.html) | `/spryker-ai-dev-sdk:spryker-feature-install` | Install a Spryker feature into an existing project, from a capability card or a feature name | Turns the integration guide into a checklist with one row per step, compares every step with the reference demo shop, moves only the modules the feature needs, covers the feature with tests, and proves the release steps; a Definition of Done script decides when the install is done | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-feature-install/README.md) |
| [`spryker-upgrade`](/docs/dg/dev/ai/ai-dev/ai-dev-upgrade-workflow.html) | `/spryker-ai-dev-sdk:spryker-upgrade` | Upgrade the project's modules and features to a newer Spryker release | Checks first whether the customizations are covered by tests at all, resolves the constraint blockers that stop a release-group bump, then detects the silent damage a heavily customized project would otherwise ship; also updates the Docker SDK, the deploy files, and the developer tools, applies security and performance fixes, finds the release steps, and writes a report of the upgrade | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-upgrade/README.md) |

</div>

### Project setup skills

The `project-starter-wizard` runs these as its steps, and each also works standalone on an existing project.

<div class="width-100">

| Skill | Command | Purpose | Benefits | Reference |
|-------|---------|---------|----------|---------|
| `project-ci-generator` | `/spryker-ai-dev-sdk:project-ci-generator` | Transform an inherited product-style CI setup into a single, lean project CI pipeline | Reads the CI that actually exists rather than applying a template; proposes a keep/drop plan for approval before deleting anything; ports the same jobs to GitLab or Bitbucket | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/project-ci-generator/README.md) |
| `configure-codebase` | `/spryker-ai-dev-sdk:configure-codebase` | Register a custom namespace instead of `Pyz` and wire autoload, frontend build, and Codeception to resolve it | One pass covers every place the namespace must be declared, so the project builds, lints, and tests under its own name | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/configure-codebase/README.md) |
| `brand-project` | `/spryker-ai-dev-sdk:brand-project` | Apply or change the project's brand identity — name, development domain, Docker namespace, palette, and logo | Repeatable any time, not only at project start; works pre- or post-boot | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/brand-project/README.md) |
| `configure-services` | `/spryker-ai-dev-sdk:configure-services` | Change what infrastructure the project runs on, or build a new environment deploy file | Surgical edits to the keys it owns; neighboring deploy-file blocks stay untouched | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/configure-services/README.md) |
| `define-stores` | `/spryker-ai-dev-sdk:define-stores` | Create or redefine a DMS project's stores and region before the first boot | Clears the hardcoded store and locale literals that otherwise abort the boot | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/define-stores/README.md) |
| `project-data` | `/spryker-ai-dev-sdk:project-data` | Populate, reshape, reduce, clean up, or remove the project's import data | One skill for every `data/import` change — adapt the demo shop to your stores, generate a catalog from images, or start with no demo data at all | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/project-data/README.md) |
| `spryker-import-tools` | `/spryker-ai-dev-sdk:spryker-import-tools` | Read, filter, edit, and validate data import CSV files and manifests | Reliable where shell tools corrupt multi-line quoted fields; the `validate.php gate` command runs all data checks in one call and catches boot-aborting data in seconds | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-import-tools/README.md) |
| `boot-and-verify` | `/spryker-ai-dev-sdk:boot-and-verify` | Take a transformed project from "files written" to "verified running" | Per-store verification of storefront, Back Office, search, and queues against a fixed check list built from the project; scripts run the mechanical checks over HTTP and from the database, and an independent verifier agent checks the browser flows; every check needs a verdict | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/boot-and-verify/README.md) |
| `curate-golive-data` | `/spryker-ai-dev-sdk:curate-golive-data` | Make the data the project keeps production-safe before go-live | Resolves the go-live warnings the data and boot steps surface — placeholder tax rates, Spryker CDN imagery, demo accounts | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/curate-golive-data/README.md) |
| `translate-content` | `/spryker-ai-dev-sdk:translate-content` | Translate storefront content into a project locale | Strictly per-locale and opt-in; covers glossary as well as catalog, CMS, navigation, and labels | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/translate-content/README.md) |

</div>

### Demo preparation skills

The `demo-prep-wizard` runs these as its phases, and each also works standalone.

<div class="width-100">

| Skill | Command | Purpose | Benefits | Reference |
|-------|---------|---------|----------|---------|
| `demo-intake` | `/spryker-ai-dev-sdk:demo-intake` | Turn a customer briefing — a `.docx`, `.pdf` or `.txt` brief, a demo script, a reference URL, or a verbal brief — into structured input | Read-only on the source; states what is known, names where the data is, and marks every unanswered question | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/demo-intake/README.md) |
| `harvest-source-materials` | `/spryker-ai-dev-sdk:harvest-source-materials` | Collect product data, product images, editorial images, and brand assets from the customer's public site or a supplied export | Collects only what the demo needs, into a folder beside the project; records every limit of the collection | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/harvest-source-materials/README.md) |
| `match-reference-design` | `/spryker-ai-dev-sdk:match-reference-design` | Make the storefront look like a reference site — homepage composition, navigation, and CMS blocks | One change per cycle, each with a screenshot before and after; every step is reversible | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/match-reference-design/README.md) |
| `demo-run-sheet` | `/spryker-ai-dev-sdk:demo-run-sheet` | Write the demo handover report: environment, demo accounts, products, categories, demo points, what to watch out for, and how each part is built | Every link, login, price, and facet is read from the running shop and tested; HTML that keeps its format when pasted into a document, or Markdown | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/demo-run-sheet/README.md) |

</div>

### Development skills

<div class="width-100">

| Skill | Command | Purpose | Benefits | Reference |
|-------|---------|---------|----------|---------|
| `ai-dev-setup` | `/spryker-ai-dev-sdk:ai-dev-setup` | Generate rules, an agents/context file, and skills for the project and the chosen AI tool | One command sets up consistent AI tooling for the whole team; detects the coding agent (Claude Code, GitHub Copilot CLI, VS Code) and writes the files it reads; also refreshes the rules and context file from the latest upstream content, or installs only the rules without Docker and Composer | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/ai-dev-setup/README.md) |
| `code-review` | `/spryker-ai-dev-sdk:code-review` | Review a diff, a branch, a PR, or a list of files against Spryker coding standards — by default, the diff against `master` | Splits the change across parallel reviewer agents, checks frontend files against the Yves, Back Office, and Merchant Portal rules, and returns findings with file and line references; you choose which ones to fix | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/code-review/README.md) |
| `propel-schema` | `/spryker-ai-dev-sdk:propel-schema` | Create, update, and review Propel ORM schema files | Follows Spryker schema conventions automatically; a generator writes a new table with its primary key, foreign keys, indexes, and behaviors | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/propel-schema/README.md) |
| `data-import` | `/spryker-ai-dev-sdk:data-import` | Create or fix the data importer of an entity — the import module, its plugin registration, the `data/import` entry, and a sample CSV | Generates importers that fit Spryker's data-import path from the table's Propel schema; checks an import by the row count in the database. To fill or change existing import CSV files, use `project-data` | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/data-import/README.md) |
| `static-validation` | `/spryker-ai-dev-sdk:static-validation` | Run static analysis over only the code that changed against a base branch — PHP and frontend | Validates the diff rather than the whole project; groups PHP by changed file or by whole changed module; validates the Propel schema and transfer definitions of the project when one of these XML files changes. To check changed test files with Code Sniffer, add the `--include-tests` option | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/static-validation/README.md) |
| `payment-template` | `/spryker-ai-dev-sdk:payment-template` | Scaffold payment method integration | Follows Spryker payment module patterns end-to-end | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/payment-template/README.md) |
| `yves-atomic-frontend` | `/spryker-ai-dev-sdk:yves-atomic-frontend` | Create and override atomic design components for the Yves storefront — Twig, SCSS, and TypeScript | Components match the project's atomic conventions; a generator writes a new component and refuses a name that shadows a core component; catches project-specific pitfalls such as an `index.ts` that replaces the core entry or a same-name component that silently shadows a core one | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/yves-atomic-frontend/README.md) |
| `yves-twig-integration` | `/spryker-ai-dev-sdk:yves-twig-integration` | Place a feature's Yves widgets and components in the project's own Twig templates after an install or upgrade | Finds widgets that templates the project overrides no longer render; takes what goes where from the vendor templates and how it looks from the project's design; applies only the placements the developer picks | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/yves-twig-integration/README.md) |
| `backoffice-frontend` | `/spryker-ai-dev-sdk:backoffice-frontend` | Build or override Back Office pages — Zed Twig templates, navigation and ACL, and Back Office JavaScript and SCSS | Overrides extend core blocks instead of copying them; covers the cache warm-ups a new template, menu entry, or action needs before it shows up | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/backoffice-frontend/README.md) |
| `find-existing-capability` | `/spryker-ai-dev-sdk:find-existing-capability` | Check whether Spryker already ships a capability before anything new is designed | Searches the Spryker capability map, reads the install status from `composer.lock`, and gives one verdict per capability: extend it, install the missing part, install the feature and then extend it, build only the gap, or build new; report-only | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/find-existing-capability/README.md) |
| `product-requirement-document` | `/spryker-ai-dev-sdk:product-requirement-document` | Turn a feature idea into a research-grounded product requirement document before any code is written | Spec-before-code; assigns a real Spryker actor to every story; cuts ambiguity before implementation | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/product-requirement-document/README.md) |
| `technical-specification` | `/spryker-ai-dev-sdk:technical-specification` | Design, together with you, how a new feature fits into the Spryker architecture — from a product requirement document or your business requirements — before any code is written. Starts only when you run the command; the assistant does not load it on its own | One Markdown file per ticket with Mermaid diagrams — module dependency graph with release types, ERD, transfer model, and flow diagrams — plus module API signatures, a test coverage outline, and risks; no implementation code. Saved to `resources/plan/tech-spec/<Domain>/<TICKET>-<feature-name>-tech-spec.md` by default; your project can use another location | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/technical-specification/README.md) |
| `spryker-refresher` | `/spryker-ai-dev-sdk:spryker-refresher` | Run the right post-change console and composer commands after edits | Owns the file-to-command mapping (codegen, caches, frontend builds, class-resolver); a script plans the commands for the changed files, runs them in dependency order, and stops at the first failure; no missed cache rebuilds | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-refresher/README.md) |
| `spryker-docs-research` | `/spryker-ai-dev-sdk:spryker-docs-research` | Look up the right answer in official Spryker documentation | Grounds AI work in documented behavior rather than the model's memory; falls back gracefully when MCP tools are unavailable | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-docs-research/README.md) |
| `spryker-runtime` | `/spryker-ai-dev-sdk:spryker-runtime` | Drive the running Spryker application — Yves, Back Office, Merchant Portal, console, HTTP | Real authenticated sessions; reads the hosts and the seeded accounts from the project, and logs in and fetches pages by script without a browser — on a local shop only; read-only DB, Redis, and queue inspection; reusable building block for higher-level skills and agents | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-runtime/README.md) |
| `ai-runtime-debugging` | `/spryker-ai-dev-sdk:ai-runtime-debugging` | Inspect Spryker runtime state safely from an AI session | `[AI-DEBUG]` tagged-log pattern plus optional XDebug step-debug; built-in cleanup of debug instrumentation before commit | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/ai-runtime-debugging/README.md) |

</div>

### Testing and performance skills

<div class="width-100">

| Skill | Command | Purpose | Benefits | Reference |
|-------|---------|---------|----------|---------|
| `codecept-functional` | `/spryker-ai-dev-sdk:codecept-functional` | Write, fix, and run Codeception unit and functional tests; find the assertions that static analysis already enforces | Tests follow Spryker test patterns out of the box; a lookup table names the PHPStan, Code Sniffer, or Architecture Sniffer rule that makes an assertion redundant, and the properties that always need a test; for a new module, a generator writes the test class, the tester, and the suite configuration | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/codecept-functional/README.md) |
| `cypress-tests` | `/spryker-ai-dev-sdk:cypress-tests` | Create, run, review, and validate Cypress end-to-end tests | Day-to-day E2E work against your project's own suite — storefront, Back Office, Merchant Portal, and Glue API | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/cypress-tests/README.md) |
| `cypress-migration` | `/spryker-ai-dev-sdk:cypress-migration` | Replace Spryker's demoshop test suites with a project-owned Cypress baseline | One-time migration; vendors in a proven reference implementation, wires up CI, and generates the companion `cypress-tests` skill for the project | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/cypress-migration/README.md) |
| `spryker-qa-coverage` | `/spryker-ai-dev-sdk:spryker-qa-coverage` | Turn acceptance criteria into a four-bucket test plan executed against the live app | Coverage goes beyond literal acceptance criteria — happy, negative, authorization, and corner cases; reports pass/fail with real evidence | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-qa-coverage/README.md) |
| [`spryker-profiler`](/docs/dg/dev/ai/ai-dev/ai-dev-profiler-workflow.html) | `/spryker-ai-dev-sdk:spryker-profiler` | Read and configure the Spryker WebProfiler — every metric it recorded about a request | Real measurements instead of guesses; finds N+1 duplicates, Redis and search call counts, and the heaviest request; also fixes a profiler that shows no data | [README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-profiler/README.md) |

</div>

## Agents

Agents are delivered through `ai-dev:setup` (every supported AI tool with an agents directory) or the plugin (Claude Code and GitHub Copilot CLI).

Each agent does one narrowly defined job in its own context and reports back — the "never" boundaries in the table are what make the results trustworthy. In Claude Code, the tool settings of the agents enforce the read-only boundaries: `spryker-code-reviewer`, `spryker-feature-expert`, `spryker-issue-diagnoser`, and `spryker-screenshot-collector` cannot use the file edit and write tools, and `spryker-verifier` cannot edit files. Other coding agents apply these boundaries through the agent instructions only.

<div class="width-100">

| Agent | Purpose | Benefits |
|-------|---------|----------|
| `spryker-code-reviewer` | Review code against Spryker's coding standards and architectural rules | Deeper, Spryker-aware review than a generic linter; catches layer-architecture and module-convention issues |
| `spryker-feature-expert` | Answer "how does feature X work in this project / in Spryker" | Pushes back when the user's framing reinvents an existing primitive; surfaces canonical patterns first; never edits code |
| `spryker-verifier` | Verify that a specific behavior holds in the running Spryker environment | Returns PASS / FAIL / BLOCKED per acceptance criterion with raw evidence; never lies green; never tries to fix |
| `spryker-issue-diagnoser` | Investigate why something failed and return a root cause | Reads logs, DB state, queue, search, browser console — returns a suggested direction; never attempts the fix itself |
| `spryker-data-seeder` | Create small additive test data through Spryker's existing import path | Safe and incremental — CSV + `data:import` only; never edits code, never writes directly to the database |
| `spryker-screenshot-collector` | Capture screenshots and GIFs of pages and flows for demos and documentation | Pure capture — never asserts whether something works, never investigates failures, never edits |

</div>
