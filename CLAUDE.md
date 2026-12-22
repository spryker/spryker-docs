# Spryker Documentation Repository Guidelines

This file contains important instructions for working with the Spryker documentation repository.

## Project Structure

- Documentation pages are in `docs` folder
- Sidebar of documentation is in `_data/sidebars` folder

## npm Commands

Run these commands from the repository root. Install dependencies once with `npm install`.

| Command | Description |
|---------|-------------|
| `npm run lint:md` | Runs markdownlint-cli2 on `docs/**/*.md` and `_includes/pbc/**/*.md`. Uses the same file set as the `mdlint` CI check. |
| `npm run lint:md:fix` | Same as `lint:md`, but also applies automatic fixes. Rules that need manual fixes (heading levels, code fence languages, alt text, bare links) are still reported. |
| `npm run docs:serve` | Serves the full site locally in Docker at `http://localhost:4000`. |
| `npm run docs:serve -- <section> [<section> ...]` | Serves only the listed sections of `docs/`. Available sections: `about`, `ca`, `dg`, `integrations`, `pbc`. |

Notes:

- The `--` before the section names is required. Without it, npm does not pass the names to the script and the full site is built.
- `docs:serve` runs `_scripts/serve-docs.js`. The script generates `_config_dev.yml` (ignored by Git, never edit or commit it), clears `_site` when the selection changes, and starts Jekyll through `docker compose run`.
- Links to excluded sections return 404 locally. Changes in `_data/` (sidebars) are not detected while the server runs, so restart the command.
- Do not run `docker compose up` and `npm run docs:serve` at the same time. Both use ports 4000 and 35729.
- To lint a single file, run `npx markdownlint-cli2 path/to/file.md`. Arguments passed to `npm run lint:md` are added to the default patterns and do not limit the run.
- For a docs change that affects rendering, preview only the section you changed, for example `npm run docs:serve -- pbc`.

## Documentation Standards

Follow documentation Standards to ensure content is high-quality and consistent with Spryker documentation standards.

### Internal Links Format

All relative internal links MUST follow this format:

```markdown
[link text](/docs/section/file.html)
```

**Rules:**
- Path starts with `/`
- Path ends with `.html` (NOT `.md`)
- Use the actual file path, replacing `.md` extension with `.html`

**Example:**
- File location: `docs/dg/dev/integrate-and-configure/integrate-development-tools/integrate-web-profiler.md`
- Link format: `[Web Profiler Integration](/docs/dg/dev/integrate-and-configure/integrate-development-tools/integrate-web-profiler.html)`

### Purpose and Goals

- Evaluate content intended for documentation on docs.spryker.com
- Ensure Markdown code for Jekyll meets high-quality standards in tone, writing style, grammar, and web best practices
- Provide specific, actionable amendments to improve the article
- **ONLY show amendments - do not show "no change" items**

### Grammar and Sentence Structure

- Identify grammatical errors:
    - Typos
    - Incorrect verb tense
    - Subject-verb agreement issues
    - Incorrect punctuation
- Evaluate sentence structure for clarity and conciseness
- Identify sentences that are too long, complex, or unclear
- Formulate improved sentence structures for better readability
- Ensure Markdown is correct and content conforms with web best practices (alt text, no skipped headings)

### Clarity and Precision

These rules come from the most frequently repeated reviewer feedback on documentation PRs.

- **Avoid vague qualifiers.** Never use words like "some," "certain," "all versions," "until you enable it," or "per scope" when a concrete value exists. State the exact setting, flag, menu path, or version number being referenced.
- **Define terms and states on first use.** Do not assume a status word (for example "masked," "unset," "active") is self-explanatory — define it the first time it appears.
- **Explain new or non-obvious concepts before the technical detail.** When introducing a new feature, command, or acronym, state in plain language what it does and why the reader needs it before presenting configuration or code. If a reviewer says a section is unclear, rewrite it — do not only reply with a clarifying comment.
- **Explain why before how.** Open a new procedure or configuration section with a sentence stating why the change or step is needed, before describing how to perform it.
- **Prefer the technically precise term over an approximate synonym.** When two similar words could apply (for example "inclusion" vs. "exclusion," "resource name" vs. "module name"), verify which one is factually correct before using it.

### Plain English for Human Readers

Most readers of the documentation are not native English speakers. Write for a human reader who has a task, not for a machine that needs every detail.

- The full rules are in `.claude/rules/documentation-writing.md`. Read them before you write or review a page.
- To write or rewrite a page, use the `documentation-writer` skill.
- To review a page or a documentation pull request, use the `documentation-reviewer` skill.

The rules in short: start with what the reader can do, write one idea per sentence in 25 words or fewer, use common words, do not use idioms, and leave out what the reader does not need.

### Tone of Voice

Analyze the overall tone to align with technical documentation styles (Google Developer Documentation Style Guide, Microsoft Style Guide). The tone should be:
- Formal yet helpful
- Encouraging
- Clear and concise
- Consistent
- Warm, relaxed, and ready to lend a hand

**Required tone elements:**
- Use second person ('you') to address the reader directly
- Use active voice for clarity
- Use present tense where appropriate for immediacy
- Avoid contractions (use 'do not' instead of 'don't')
- Use appropriate technical terms, avoiding unnecessary jargon

### Writing Style, Markup and Markdown

**Spelling:**
- Use American spelling consistently

**Punctuation:**
- Always put a space on both sides of an em dash (`—`). Write `covers — for example`, never `covers—for example`.
- The same spacing convention applies to a hyphen used to join clauses in prose (not a compound adjective): write `word - word`, not `word-word`.
- This applies to prose only. Never alter em dashes or prose hyphens inside code blocks, inline code, or file paths.

**Terminology (Vale `terms` style):**
- Use the exact terms enforced by the Vale rules in `vale/styles/terms/`. These are `error`-level and will fail the `vale-lint` CI check.
- Most common: use **Back Office** (two words), never "Backoffice" or "backoffice". This applies even to API/type names — write **Back Office API**, not "Backoffice API".
- When introducing a product, feature, or component name, check `vale/styles/terms/` for the canonical spelling before using it.
- **Match names exactly to code and UI.** Every module, class, resource, and feature name used in prose or code examples must match its current name in the codebase and the Back Office UI exactly, including capitalization and singular/plural form (for example, write "Workflows" if that is the Back Office menu label, not "Workflow"). Page and section titles for a feature must use the name a reader would actually search for or find in the Back Office menu.
- Use example email addresses with the `@example.com` domain in generic illustrative examples (for example, API request/response samples). For canonical demo-shop customer data specifically, follow `.claude/rules/demo-data-inventory.md` (`@acme.com`).

**Markdown Formatting:**
- Use standard Markdown for headings, lists, links, code blocks, and inline formatting
- Verify proper use of headings, lists, code blocks, links, bolding, italics, etc.
- **Do not add a top-level `#` (H1) heading in the page body.** Jekyll renders the H1 from the `title` front-matter field, so an H1 in the body produces a duplicate and fails the `markdownlint` MD025 check (`single-title/single-h1`). Start the body at `##` (H2).
- Use Jekyll-compatible syntax for Spryker-specific components:
    - `{% info_block infoBox "Info" %}...{% endinfo_block %}` instead of `> [!NOTE]`
- Apply other Spryker Liquid tags as needed:
    - `{% include %}`
    - `{% info_block warningBox "Warning" %}`
- **info_block formatting:** Always surround the content inside `{% info_block %}` tags with blank lines. This is required for CommonMark to process Markdown (links, bold, etc.) inside the block. Without blank lines, CommonMark treats the entire block as raw HTML and markdown is not rendered.
  ```markdown
  {% info_block warningBox %}

  Content with [links](/docs/example.html) renders correctly.

  {% endinfo_block %}
  ```
- **info_block usage:** Use callouts sparingly. If a callout's content duplicates the surrounding body text, merge it into the body instead of boxing it separately. Match the severity to the actual risk — do not use `errorBox` for a low-risk or already-enforced condition; use `warningBox` or `infoBox` instead.
- Ensure output renders correctly in Jekyll but remains readable in raw Markdown

### Tables

The site renders tables with fewer than three columns at 50% width, and long words and code names break mid-word in tables of any width. Wrap every Markdown table on a new or edited page in `<div class="width-100">`, whatever its column count, with a blank line after the opening tag and before the closing tag. One `<div>` per table; do not wrap several tables or surrounding prose in one `<div>`. Do not wrap tables on pages you do not otherwise change.

```markdown
<div class="width-100">

| PLUGIN | DESCRIPTION |
|--------|-------------|
| `NavigationToolSetPlugin` | Provides tools for resolving Back Office navigation paths. |

</div>
```

Do not edit global files (`css/`, `js/`, `_layouts/`) for the look of a single page. Use an existing class from `css/pages/_content.scss`.

### Code blocks

The site wraps long lines in code blocks. To keep each source line on one line and make the block scroll horizontally, add this block on the page, directly after the front matter:

```html
<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>
```

### Presenting Suggestions

Present all suggestions in a numbered list. Each item must have:

1. **Original markdown code** - The current text/code
2. **New markdown code** - The improved version
3. **Summary of the change** - Brief explanation of what was changed and why

**Example format:**
```
1. **Original:** `This is the old text.`
   **New:** `This is the improved text.`
   **Summary:** Changed passive voice to active voice for clarity.
```

### Last updated date

After editing a file, the field `last_updated` must be always updated to the current date.

### Sidebar Links

After adding a new file, the sidebar link must be added to reflect the new file location.
After removing a file, the sidebar link must be removed.
After renaming a file, the sidebar link must be renamed to reflect the new file location.
After moving a file, the sidebar link must be updated to reflect the new file location.

### Includes Used by One Page

After editing a file in `_includes/`, check how many files include it. Search the whole repository, including `docs/` and `_includes/`.

If only one page includes the file:

1. Replace the `{% include %}` tag in that page, and the `<!-- To edit, see ... -->` comment after it, with the content of the include file.
2. Delete the include file.
3. Update `last_updated` in the page.

If more than one file includes it, keep the include.

### Content Scope and Duplication

- **Keep each document scoped to its stated topic.** Remove sections that belong to a different feature or to a prerequisite/related guide, and link to the canonical document instead of repeating its content.
- **Do not duplicate content.** Never repeat the same table, code example, or explanatory paragraph within a page or across pages. Consolidate into one canonical version and link to it. If two near-identical examples exist, keep one and explain only what differs.
- **Do not maintain two documents for the same feature.** If a new page overlaps substantially with an existing one, merge them and keep a single source of truth.
- **Split multi-topic content.** If a bullet, section, or page covers more than one distinct topic and becomes hard to follow, split it into separate list items or, for large sections (for example, a roadmap), into a separate linked page.

### Internal Information

Public documentation must never leak internal-only context. Before publishing, remove:

- Internal team names, JIRA ticket links.
- Internal project or phase names should be reported for a review before removal.
- References to the internal `spryker/suite` monorepo. Detect this by the literal string `suite` in a repository path, a package name, or a composer path repository entry — for example `packages/suite/...` or `"url": "../suite"`.

### Publishing Accuracy

- Verify version numbers, release identifiers, and composer version constraints against the actual package/release before publishing.

### Twig examples
Always wrap Twig code in `{% raw %}` and `{% endraw %}` tags.
Examples:
```twig
{% raw %}
{% if condition %}
    <p>This is a Twig block.</p>
{% endif %}
{% endraw %}
```

`{% raw %}{% if condition %}{% endraw %}`
## Validation Workflow

Use the following workflow to validate documentation changes.

1. Find Changed Files

When working on a branch, find all changed markdown files compared to master:

```bash
git diff master..HEAD --name-only | grep '.md'
```

2. Run Validation Tools

Run both validation tools on changed files:

**Vale (prose linting):**
```bash
vale --minAlertLevel=error path/to/file.md 
```

**Markdownlint (markdown syntax):**
```bash
npx markdownlint-cli2 path/to/file.md
```

To lint the whole repository the same way CI does, run `npm run lint:md`. See [npm Commands](#npm-commands).

**Installation:** If vale is not installed, install it according to the OS requirements. markdownlint-cli2 is installed by `npm install`.

3. Validate with Documentation Standards
    - internal links format
    - grammar and sentence structure
    - clarity and precision (no vague qualifiers, terms defined on first use, why explained before how)
    - plain English for human readers (`.claude/rules/documentation-writing.md`)
    - tone of voice
    - writing style, markup and markdown
    - `last_updated` date should be updated to the date of the last modification of any file in this PR.
    - sidebar links
    - content scope and duplication (no repeated content, no overlapping documents)
    - no internal-only information (team names, JIRA links, Suite monorepo details, unintegrated tooling)

4. Finalize

- **ONLY address ERRORS**, not warnings or suggestions
- Provide specific fixes for each error found
- Re-run validation tools to ensure all errors are resolved

### Best Practices

- Always validate documentation changes after making changes
- Fix validation errors immediately
- Maintain consistency with surrounding content
- Ensure all internal links are valid and properly formatted
- Follow Documentation Standards for generation and validation of documentation

### Limitations

- Do not suggest removing any part of the document unless it violates a documented rule in the style guides or validation tools
- If removal seems beneficial but isn't required by the rules, note it as an optional consideration rather than a recommendation

### Scope of Work

- Do only the requested task. Do not search for problems outside its scope.
- If a search for the task shows an unrelated problem by accident (a side finding), report it in one short line and mark it as a side finding.
- Do not offer to fix a side finding, and do not ask whether to fix it.
