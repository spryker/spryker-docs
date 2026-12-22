---
title: Find Yves overrides affected by an update
description: Learn how to use the frontend-overrides command to find the project-level Twig, SCSS, and TypeScript overrides that miss a core change after a Composer update.
keywords: frontend-overrides, Yves, override, update, upgrade, twig, scss, typescript, composer, development module, ai assistant
last_updated: Dec 22, 2026
template: howto-guide-template
related:
  - title: Installing features and updating modules
    link: docs/dg/dev/updating-spryker/installing-features-and-updating-modules.html
  - title: Testing updates
    link: docs/dg/dev/updating-spryker/testing-updates.html
  - title: Overriding components
    link: docs/dg/dev/frontend-development/latest/yves/atomic-frontend/managing-components/overriding-components.html
  - title: Frontend builder for Yves v2
    link: docs/dg/dev/frontend-development/latest/yves/frontend-builder-for-yves-v2.html
---

When a project overrides a core Yves file, a fix that core later makes in that file may not reach the project. Composer does not tell you about it, so the fix gets lost.

Starting from `spryker/development` version 3.61.0, the `vendor/bin/frontend-overrides` command finds these files. After a Composer update, it lists the Twig, SCSS, and TypeScript overrides that miss a core change and shows what to change in each of them. It also writes a task that an AI assistant can follow to port the changes.

The command does not edit your overrides. It covers Yves only, not the Back Office or the Merchant Portal.

## Prerequisites

- `spryker/development` 3.61.0 or later.
- `spryker/setup-frontend` 1.9.0 or later.
- `spryker-shop/shop-ui` 2.9.0 or later, with the npm packages of the project installed. If your project still uses ShopUi 1, see [Upgrade to frontend builder v2 for Yves](/docs/dg/dev/upgrade-and-migrate/upgrade-to-frontend-builder-v2-for-yves.html).
- Node.js 24 or later in the container or shell where you run the command.

## Set up the command

The command compares the project before and after an update, so it needs a copy of the state before the update. A Composer hook saves this copy. Set up the hook before you update the other packages: an update that runs without the hook cannot be compared.

1. Update only the package that contains the command:

    ```bash
    docker/sdk cli composer update spryker/development
    ```

2. Register the console command that reads the block structure of Twig templates:

    **src/Pyz/Zed/Console/ConsoleDependencyProvider.php**

    ```php
    use Spryker\Zed\Development\Communication\Console\TwigStructureConsole;

    protected function getConsoleCommands(Container $container): array
    {
        ...
        if ($this->getConfig()->isDevelopmentConsoleCommandsEnabled()) {
            ...
            $commands[] = new TwigStructureConsole();
        }

        return $commands;
    }
    ```

3. Build the Yves frontend. The build writes the project namespaces and themes that the command reads:

    ```bash
    docker/sdk cli vendor/bin/console frontend:yves:build
    ```

4. Run the command for the first time:

    ```bash
    docker/sdk cli vendor/bin/frontend-overrides
    ```

    The command adds the `pre-update-cmd` and `post-update-cmd` scripts to `composer.json`. It then stops with the message `No state from before a composer update is saved` and exit code 1. This is expected: there is no update to compare yet.

5. Commit `composer.json`.

### What the Composer hook does

The hook consists of two scripts that Composer runs on every update:

<div class="width-100">

| SCRIPT | DESCRIPTION |
| --- | --- |
| `pre-update-cmd` | Before the update, saves `composer.lock`, `vendor/composer/installed.json`, and the `Theme` directories of the core packages and the project to `data/frontend-overrides/`. If the current list is not finished, keeps the copy that is already there. |
| `post-update-cmd` | After the update, saves the new `composer.lock`. The command uses it to detect that `composer.lock` later changed without an update, for example, when you switched branches. |

</div>

- The scripts that you already have for these events stay. The hook is added after them.
- If the hook fails, it prints the cause, and the update continues. The command cannot compare that update.
- Do not commit `data/frontend-overrides/`. The `/data/*` line in the default `.gitignore` of a Spryker project already excludes it.

If the command cannot add the scripts without reformatting `composer.json`, it prints them. Add them yourself:

```json
"scripts": {
    "pre-update-cmd": [
        "<your existing command>",
        "<pre-update-cmd printed by the command>"
    ],
    "post-update-cmd": "<post-update-cmd printed by the command>"
}
```

## Check an update

1. Update the packages as usual:

    ```bash
    docker/sdk cli composer update "spryker-shop/*"
    ```

2. Run the command:

    ```bash
    docker/sdk cli vendor/bin/frontend-overrides
    ```

    Example output:

    ```text
    Overrides report  data/frontend-overrides/before -> now
    1 package changed in vendor/composer/installed.json; 3 project overrides of core files compared.

      To do             3  files need a core change: see TO DO
      Decided           0  files have every core change decided in overrides.reviewed.json
      Nothing to do     0

    TO DO: 3 files need the core change
    ------------------------------------------------------------------------------

       1  TypeScript CartPage  cart-title.ts    apply the core diff (merges cleanly)
       2  Twig       CartPage  cart-title.twig  apply the core diff (merges cleanly)
       3  SCSS       CartPage  cart-title.scss  apply 1 style change
    ```

3. To see what to change in a file, pass its name or a part of its path:

    ```bash
    docker/sdk cli vendor/bin/frontend-overrides cart-title.twig
    ```

    Example output:

    ```text
    [1/1] cart-title.twig  Twig, CartPage
        Your file    src/Pyz/Yves/CartPage/Theme/default/components/molecules/cart-title/cart-title.twig
        What to do   Your template is a full copy of the core template. Apply the core diff below to it. A three-way merge applies it without conflicts.
        Core file    src/SprykerShop/Yves/CartPage/Theme/default/components/molecules/cart-title/cart-title.twig  (spryker-shop/cart-page 1.1.0 -> 1.2.0)
        Your edits   none after the update

        Core diff (- removed by core, + added by core)

        @@ -1,3 +1,4 @@
         <div class="cart-title">
             <h1>{% raw %}{{ data.title }}{% endraw %}</h1>
        +    <span>{% raw %}{{ data.itemCount }}{% endraw %}</span>
         </div>
    ```

## Port the changes

Port the changes by hand or with an AI assistant, then run the command again. Ported files leave the `TO DO` list.

To port with an AI assistant that can edit files and run commands in your project, ask it:

```text
Do the task in data/frontend-overrides/task/task.md
```

The task contains the porting rules and, for each file, the core version before and after the update. It tells the assistant to change only the listed files, record its decisions, and leave the commit to you. Review the diff before you commit it.

To get a task for only a part of the list, run the command with file names or parts of paths first.

## Close a change that the command still shows

Sometimes a file stays in the `TO DO` list although you have nothing left to do in it:

- You do not need the core change.
- Your file does the same in its own way, so the code looks different.

The command compares code, so it cannot know this and shows the file on every run. To remove the file from the list, record your decision. The decision and its reason are saved in `overrides.reviewed.json`, so your team can see why the core change is not in the file.

If an AI assistant ported the changes, it records these decisions itself, and you can skip this section.

For example, core added the item count to the cart title. Your project already shows the item count in the header, so you do not need this change:

1. In `data/frontend-overrides/task/task.md`, find the folder of the file. Open `entry.json` in this folder and find the change in `openChanges`:

    ```json
    "openChanges": [
        {
            "id": "9d5e6efc9136",
            "summary": "line 1, 1 changed line: + <span>{% raw %}{{ data.itemCount }}{% endraw %}</span>"
        }
    ]
    ```

2. In the project root, create `decisions.json` with your decision about this change:

    ```json
    [
        {
            "projectPath": "src/Pyz/Yves/CartPage/Theme/default/components/molecules/cart-title/cart-title.twig",
            "change": "9d5e6efc9136",
            "decision": "left-out",
            "note": "The project shows the item count in the header."
        }
    ]
    ```

    - `projectPath`: the path to your file, as in `entry.json`.
    - `change`: the `id` of the change from `openChanges`.
    - `decision`: `left-out` if you do not need the change, `ported` if you made it in your own way, or `already-there` if your file had it before the update.
    - `note`: the reason, for your team.

    If the file has several open changes, add an item for each of them.

3. Pass the file to the command:

    ```bash
    docker/sdk cli vendor/bin/frontend-overrides --record-decisions decisions.json
    ```

    The command adds the decision to `overrides.reviewed.json`. The file is no longer in the `TO DO` list.

4. Delete `decisions.json` and commit `overrides.reviewed.json`.

If you edit the project file later, the command shows the change again, so that you can check if your decision is still correct.

## Finish the update

You are done when the command prints `Nothing is left to port`. To see this message, run the command without file names. The next Composer update then starts a new list.

You can also update again before you are done. The files that you did not port stay in the list, and the command adds the new ones to it.

If the command shows the `CORE FILE REMOVED` section, core deleted or moved a file that you override, so your file no longer overrides anything. Find the new location of the core file and move your file there, or delete your file. Until then, the list is not finished.

## Options

<div class="width-100">

| OPTION | DESCRIPTION |
| --- | --- |
| `[file ...]` | Shows the details of the matching overrides. Accepts file names and parts of paths. |
| `--all` | Shows the details of every override in the `TO DO` list. |
| `-v`, `--verbose` | Shows every status, list, and detail. |
| `--format=json` | Prints a machine-readable report. Does not write the task for an AI assistant. |
| `--record-decisions <path>` | Adds the decisions from a JSON file to `overrides.reviewed.json`. |
| `--php <path>` | Sets the path to PHP. The command checks only Twig, SCSS, and TypeScript files, but it runs PHP to find the blocks in Twig templates. You need this option only if `php` is not available in your shell. |
| `-h`, `--help` | Shows the help message. |

</div>

The exit code is 0 when the command produces a report, even if there are files to port, and 1 when it cannot produce one.

## Statuses

The `-v` and `--format=json` options show a status for each override:

<div class="width-100">

| STATUS | DESCRIPTION |
| --- | --- |
| `needs-port` | The core change does not reach your file. Port it. |
| `core-file-removed` | The core file no longer exists. Move or delete your file. |
| `reviewed` | You recorded a decision for every core change. |
| `already-ported` | Your file already has the core change. |
| `arrives` | Your file gets the core change by itself, for example, because it extends the core template and does not replace the changed block. |
| `not-applicable` | The core change is in code that your file does not have. |
| `syntax-only` | Only the notation of the core SCSS file changed. |
| `core-base-hook-added` | Core added a [base hook](/docs/dg/dev/frontend-development/latest/yves/atomic-frontend/managing-components/extending-components.html) to the SCSS file. You can use it instead of a full copy. |
| `override-removed` | You deleted your file after the update. |

</div>

Only `needs-port` and `core-file-removed` require an action.

## Troubleshooting

<div class="width-100">

| MESSAGE | SOLUTION |
| --- | --- |
| `No state from before a composer update is saved` | The last update ran without the hook. Commit the hook in `composer.json`. The next update is compared. |
| `were not saved completely` | The hook could not copy the files and printed the cause during the update. Fix the cause. The next update is compared. |
| `changed after the last composer update without one` | `composer.lock` changed without an update, for example, when you switched branches. Run `composer update`. |
| `did not finish` | The last Composer update stopped before its end. Run `composer update` again, then the command. |
| `do not match composer.lock` | The installed packages differ from `composer.lock`. Run `composer install`, then the command. |
| `does not register the console command` | Register `TwigStructureConsole`, as described in [Set up the command](#set-up-the-command). |
| `build-config.json does not exist` | Run `vendor/bin/console frontend:yves:build`. |
| `The npm package ... is not installed` | Run `npm install` in the project root, in the same container. |
| `The command needs Node.js 24 or newer` | Run the command through `docker/sdk cli`, or install Node.js 24. |

</div>
