---
title: Upgrade Workflow
description: Upgrade a heavily customized Spryker project to a newer release — driven by the spryker-upgrade skill and its deterministic damage detectors
last_updated: Dec 14, 2026
label: early-access
keywords: ai, ai-dev, claude, claude code, copilot, spryker-upgrade, upgrade, migration, composer, release, security fixes, performance, release steps
template: concept-topic-template
related:
  - title: Workflows, Skills, and Agents
    link: docs/dg/dev/ai/ai-dev/ai-dev-workflows-skills-and-agents.html
  - title: Feature Install Workflow
    link: docs/dg/dev/ai/ai-dev/ai-dev-feature-install-workflow.html
  - title: Upgrade and migrate
    link: docs/dg/dev/upgrade-and-migrate/upgrade-and-migrate.html
  - title: Installation
    link: docs/dg/dev/ai/ai-dev/ai-dev-installation.html
---

## Availability

The `spryker-upgrade` skill is available from `spryker-sdk/ai-dev` version 0.6.4, which ships version 0.4.0 of the `spryker-ai-dev-sdk` plugin. Plugin version 0.7.0 adds the tooling alignment and the performance fixes. Plugin version 0.8.0 adds the security fixes, the release steps check, and the handover report, and supports GitHub Copilot.

To update the plugin, run `/plugin` in Claude Code and update `spryker-ai-dev-sdk` from the `spryker-plugins-official` marketplace. In GitHub Copilot, run `copilot plugin update spryker-ai-dev-sdk@spryker-plugins-official`. For installation instructions, see [Installation](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html).

## What the skill does

![upgrade](https://spryker.s3.eu-central-1.amazonaws.com/docs/dg/dev/ai-dev/upgrade-v2.png)

`spryker-upgrade` upgrades your project's modules and features to a newer Spryker release. It is built for projects with heavy `src/Pyz` customization, where the dangerous part of an upgrade is not the code that stops compiling but the code that keeps running while doing nothing.

The skill combines an orchestrated workflow with a set of deterministic detector scripts. Each script is a standalone CLI. Most of them run on host PHP using reflection or static parsing only, with no Spryker bootstrap — so they also work in CI. The coverage gate and the storage and search table counts load project classes, so they run in the project's CLI container, on PHP 7.4 or later. The Back Office crawl and the Glue API check need the booted application.

Invoke it with *"upgrade the project"*, *"update to the latest release"*, or any request to bump `spryker-feature/*` or `spryker/*` packages.

For the full flow, the design decisions, and the known limits, see the [`spryker-upgrade` README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/spryker-upgrade/README.md) in the plugin repository.

## Why silent damage is the real problem

Everything a Spryker project overrides fails quietly when core moves. A dead override still loads, a replaced plugin stack still boots, and a stale template still renders. Nothing errors — the customization simply stops taking effect.

The workflow therefore starts with a different question than "which modules changed". It asks which of your customizations would notice if they stopped working, and whether the upgrade can be verified at all.

## The phases

1. **Preflight and baselines** — boots the project before the upgrade and records snapshots of overrides, shadowed frontend files, constants, the Back Office pages, the responses of the Glue API routes, and the storage and search tables. It also records the existing test, PHPStan, code style, and evaluator results, so that existing damage is not attributed to the upgrade. `check-baselines.php` blocks the next phase until all baselines exist.
2. **Coverage gate** — before any package changes, finds the project classes that extend core and have methods that no test reaches. See [Coverage gate](#coverage-gate).
3. **Target selection** — reads the installed state from `composer.lock`, and reads the security release notes that Spryker published after the starting release.
4. **Tooling, Docker SDK, and deploy files** — updates the Docker SDK, the deploy files, and the developer tools (PHPStan, the evaluator, the code sniffer, Codeception) to the versions of the reference demo shop of the target release, each as its own commit.
5. **Constraint resolution** — relaxes patch-locked constraints, then resolves conflicts iteratively. Conflicts arrive in waves, each root bump revealing the next transitive layer.
6. **Composer update** — runs a full update in the container, then applies the security fixes. See [Security fixes](#security-fixes).
7. **Detection** — after Composer completes, runs the detectors that find the silent damage.
8. **Resolution** — merges shadowed files, rewires replaced plugin stacks, fixes broken configuration references, and requires a migration guide for every major module bump. For each deprecated plugin, the skill shows the difference to its replacement and a recommendation, and you decide: apply now, defer, or keep. An applied replacement is checked on a page or flow that uses it. When no data exists for that check, you provide the data, the replacement is reverted, or you accept it — then the report lists it as not proven.
9. **Boot and verify** — boots the upgraded project, compares the Back Office pages, the Glue API routes, and the storage and search tables with the baseline, regenerates the artifacts, and runs the full test suite in the booted environment. Only the PHPStan errors, code style violations, evaluator findings, and failing tests that are not in the baseline count as upgrade damage.
10. **New features** — lists the new packages and the new capabilities of existing modules. You decide for each one: integrate now, defer, or never. Nothing new is wired in the upgrade branch: after the upgrade pull request, the [Feature Install Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-feature-install-workflow.html) installs each accepted feature, one feature per run.
11. **Performance fixes** — checks the project against Spryker's performance guidelines. See [Performance fixes](#performance-fixes).
12. **Page checks** — checks the pages of the upgraded project in the browser.
13. **Release steps** — finds the commands that staging and production must run after the normal deployment. See [Release steps](#release-steps).
14. **Reports** — writes a report for the developer and a handover report for the development team. See [Reports](#reports).

The upgrade comes as two pull requests: the tests pull request first, then the upgrade pull request, which starts from it. Without new tests, there is only the upgrade pull request.

## Coverage gate

A dead override still loads, a replaced plugin stack still boots, and a stale template still renders. So before the upgrade, the skill checks which of your customizations have a test that would notice if they stopped working (plugin version 0.11.0 or later).

The check runs in the project's CLI container, before the first package change. It follows the calls of each test method through facades, factories, dependency providers, and plugin stacks, and lists the project classes that extend core and have methods that no test reaches. A call through a mocked factory or a mocked project class does not count. For each gap, the skill names the entry point to test through. Methods that no production code calls are listed as dead code to delete instead of testing. Factories, configuration classes, and dependency providers are wiring and need no test; other checks cover the plugin stacks and the shadowed templates.

You see the number of core-extended classes without a test and with partial tests, and choose one option:

- **Write tests for the classes without a test first** (recommended) — a test written after the upgrade pins whatever the upgrade produced and can no longer detect that it changed.
- **Cover a chosen subset** — for example, checkout, pricing, cart, and the order flow.
- **Proceed without new tests** — the report then names the areas that were verified statically only.

The new tests are committed on their own branch, green against the current version. That branch becomes the tests pull request. A test that fails after the upgrade has detected a behavior change: the skill explains the change and asks you to confirm that it is intended before it changes the expectation. It never relaxes an assertion or deletes a test to get green.

The check does not follow HTTP tests, such as Glue API tests or Cypress tests, so a class that only these tests reach counts as untested. It measures whether a test reaches a method, not how well the test asserts.

## What the detectors find

<div class="width-100">

| Detector | Damage it catches |
|----------|-------------------|
| `coverage-gaps/coverage-gaps.php` | Project classes that extend core and have methods that no test reaches, with the entry point to test each one through (plugin version 0.11.0 or later) |
| `check-vendor-class-replacement.php` | Project files that declare a vendor namespace and replace a core class outright, so the vendor implementation never loads |
| `check-constraint-style.php` | Patch-locked or exactly pinned constraints that make a feature bump unresolvable |
| `check-typed-members.php` | Untyped overrides of constants and properties that core has since typed — a fatal on class load that aborts the console itself |
| `check-dead-overrides.php` | Project methods overriding a vendor method that the new version deleted, so the project logic stops being called |
| `twig-shadow-map.php` | Shadowed Twig, SCSS, and TypeScript files whose vendor counterparts changed upstream |
| `merge-shadowed-files.php` | Runs a three-way merge for every shadowed file and sorts the outcomes into clean, identical, conflicted, and removed |
| `check-plugin-usage.php` | Vendor plugins that are missing or deprecated after the upgrade, and project plugins implementing a removed interface |
| `check-config-constants.php` | Configuration referencing a vendor constants interface or constant that no longer exists, which breaks bootstrap of every application |
| `list-major-bumps.php` | Every major module bump, with a documentation search URL, changelog URL, and compare URL per package |
| `check-baselines.php` | Missing baselines before the upgrade starts, so every later comparison has something to compare with |
| `check-added-comments.php` | Explanatory comments and suppressions (`@phpstan-ignore`, `eslint-disable`, and others) added since the upgrade began |
| `check-platform-alignment.php` | A lock file resolved on a host that does not match the project's image, and would not install there |
| `check-tooling-alignment.php` | Developer tools, the Docker SDK version, and the deploy files that do not match the reference demo shop of the target release |
| `check-constant-overrides.php` | Project constants that override a vendor constant whose value changed in the new version |
| `check-legacy-css-classes.php` | Legacy CSS classes that the vendor code still renders or selects |
| `storage-search-counts.php` | Storage and search tables that lost rows after the same import, compared before and after the upgrade |
| `backoffice-smoke.php` | Back Office navigation pages and table data endpoints that no longer answer — a vendor-to-vendor conflict can break many pages that the upgrade did not touch |
| `api-smoke.php` | Glue API GET routes that answer with a server error, another status code, or other top-level response keys than before the upgrade (plugin version 0.11.0 or later) |
| `check-security-fixes.php` | Security releases between the installed and the target release that the upgrade did not list, and fix statuses that `composer.lock` or `package-lock.json` does not confirm (plugin version 0.11.0 or later) |
| `check-performance.php` | Performance guideline pages without a recorded fix or a reason, and fixes without a size, a status, or the developer's decision |
| `resolve-constraints.php` | Runs Composer, parses root conflicts, raises the constraints the tree demands, and repeats |
| `unpin-feature-driven-modules.php` | Breaks a cohort deadlock, where a group of modules sharing a dependency must move together |

</div>

The detectors keep their snapshots and reports in `.spryker-upgrade/state/` inside the project, created self-gitignoring on first use.

Helper scripts run the detectors and the tools of each phase in one call and compare the results with the baselines (plugin version 0.11.0 or later):

- `run-detectors.php` runs the detectors of a phase in order and marks the findings that the baseline already had.
- `run-tools.php` runs PHPStan, the code sniffer, the evaluator, and the test suite with the same invocation in every phase.
- `compare-tool-runs.php` lists only the errors, violations, and failing tests that are new against the baseline.

{% info_block infoBox "Order matters" %}

The dependency between the detectors is real. The skill runs them in the correct order — baselines and replacement checks first, then the coverage gate, then constraint preflight and resolution, then post-Composer detection. Running them out of order wastes time on phantom findings.

{% endinfo_block %}

## Security fixes

The skill reads the security release notes that Spryker published after the starting release — for example, [Security release notes 202610.0](/docs/about/all/releases/security-releases/security-release-notes-202610.0.html). For each issue, it checks the installed module version in `composer.lock`:

- **The module is below its fixed version** — the skill raises the module's constraint to the fixed version and updates it, as its own commit. When that does not resolve, the skill gives the developer the output of `composer why-not`.
- **The fix needs extra steps** — a module update alone does not always fix an issue. The skill applies the code and configuration steps as their own commit. Steps for the environments go into the release steps.
- **The project overrides a file that the fix changed** — the skill does not change the override, because that can change the shop's behavior. The report lists the issue as not fixed, with the recommended fix for that file.

The skill reads the list of security releases from the Spryker security feed and records one row for each issue. `check-security-fixes.php` (plugin version 0.11.0 or later) then checks that the list covers every security release between the installed and the target release, and that each status agrees with `composer.lock` and, for npm packages, with every installed copy in `package-lock.json`. The check fails on a missing release or issue, and on a status that claims more than the lock files prove.

When the release notes cannot be read, the reports say that the security fixes are not checked.

## Performance fixes

The skill reads Spryker's [performance guidelines](/docs/dg/dev/guidelines/performance-guidelines/performance-guidelines.html) as published on the day of the upgrade. For each guideline page, it records the fixes that apply to the project, or the reason why none applies. Each fix gets a size:

- **S** — a configuration value or a flag. The skill applies it without asking.
- **M** — a package update or a change in a few files.
- **L** — a refactoring, a schema change, or a change in many files.

For the M and L fixes, you decide once for each fix: apply now, defer, or skip. A fix that changes the shop's visible behavior is not applied; the report lists it as a recommendation. The skill applies one fix at a time, as its own commit, and reverts it when the checks fail. The deferred fixes go into the report's performance backlog.

## Release steps

Through the whole upgrade, the skill writes each release action into a log: a migration, an environment variable, a one-time command, a new job, or an action that a guide names — a migration guide, the integration guide of a new feature, a performance fix, or a security release note.

Then it checks the log locally. It deploys the upgrade branch onto a copy of the production state with only the normal deployment commands, and compares the result with a fresh installation of the upgrade branch. The database, Redis, and the search engine are compared. Each difference that a command fixes becomes a release step. Before the check, the skill asks which branch production runs, which commands the deployment runs, and whether it may reset the local data.

## Reports

The skill writes two reports in `.spryker-upgrade/state/`:

- **The developer report** — for the person who ran the upgrade: what is verified, what has not failed yet, the tests that were already red before the upgrade, the replaced deprecated plugins, and the performance fixes.
- **The handover report** — for the development team that reviews, releases, and owns the result. The skill asks once for the format: Markdown, or HTML to paste into Confluence. It contains:
  - An executive summary: the goal, what was done, the changes in behavior, the security fixes, and what happens next.
  - Technical details: the pull requests, the upgrade per area, the behavior changes from replaced deprecated plugins, the database migrations, and the security fixes.
  - Action items for the development team: the review, the local environment, the release steps for staging and production, and what was not done in this upgrade.
  - The existing issues found during the upgrade, the performance guideline check, and the new Spryker features that the project can adopt.

The developer report separates what is proven from what has not failed yet: a check that did not run is named, with the damage it would have caught. Before the handover, `check-upgrade-report.php` checks both reports (plugin version 0.11.0 or later). The handover report must contain every security issue, every finding, every deferred performance fix, an entry for every release between the installed and the target release, and a state for every release step. A release step that the run could not prove is listed with its reason, and the skill tells you each of these open items.

## Run the detectors in CI

Two detectors are cheap enough to gate every pull request, and both catch damage that is otherwise invisible until runtime:

```bash
php $UP/check-typed-members.php     # fatals on class load
php $UP/check-plugin-usage.php      # missing plugins
```

Neither needs a snapshot, a database, or a search backend — only an installed `vendor/` directory. Failing the build on exit code 1 turns "the Back Office returns 500 after deploy" into a red pipeline.

For dependency-bumping pull requests, also wrap the change in a snapshot and verify pair for `check-dead-overrides.php` and `twig-shadow-map.php`, because those compare against pre-upgrade state and cannot work from a single point in time. Where CI boots the application, run `backoffice-smoke.php --baseline` on the base branch and a plain run on the pull request to catch vendor-to-vendor conflicts that no static check sees.

You can also gate `coverage-gaps.php` in CI where the job has the project's `vendor/` directory, but gate it on a ratchet rather than on zero: record the number of core-extended classes without a test from `.spryker-upgrade/state/coverage-gaps-report.json`, and fail when a pull request increases it. New customization then arrives with a test, instead of the project needing a coverage project before anyone can merge.

## Known limits

No detector covers Propel schema merges, glossary keys, ACL and navigation for new Back Office routes, or pure behavioral change. Those remain process gates and tests, and the skill marks them as such.

Published migration guides are also sometimes stale or absent, so the skill treats the tag diff, not the guide, as the source of truth.

## Requirements

- A Spryker project with Composer installed, and host PHP available to run the detector scripts
- A running Docker environment of the project (`docker/sdk`); the scripts that run in the project's CLI container need PHP 7.4 or later there
- An AI tool with the SDK's skills loaded — either through the plugin in Claude Code or GitHub Copilot CLI, or via `ai-dev:setup` for another supported tool. See [Installation](/docs/dg/dev/ai/ai-dev/ai-dev-installation.html).
