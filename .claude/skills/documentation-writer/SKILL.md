---
name: documentation-writer
description: Write or rewrite a Spryker documentation page for human readers in plain English, for readers who are not native English speakers. Use this skill whenever you create a new page under `docs/` or `_includes/`, add a section to a page, rewrite a page that is hard to read, or get feedback that a page "sounds like AI", is too dense, or is hard to understand - even if the user only says "document this" or "write the docs for X".
---

# Documentation writer

Write a page that a developer who is not a native English speaker can use after one read.

The rules are in `.claude/rules/documentation-writing.md`. Read that file in full before you write. This skill only describes the order of work. The `documentation-reviewer` skill checks against the same file.

## Process

1. **Know the reader.** Answer the questions from section 1 of the rules: who reads the page, what they want to do, what they already know. If the request does not tell you, ask the user. Do not guess.
2. **Collect the facts.** Read the code, the ticket, or the existing page. Check every name, version, and command against its source. Plain language does not help when the content is wrong.
3. **Pick the page type.** Use the matching template in `_templates/`. One page has one type: a concept page explains, a how-to guide gives steps, a reference page lists.
4. **Write the outline first.** List the headings in the order of what the reader does. Show the outline to the user when the page is new or longer than one screen.
5. **Write the text.** Follow sections 2 to 5 of the rules while you write. Do not write a dense draft first and simplify it later.
6. **Do the final read.** Answer the questions from section 6 of the rules. Fix every "no". Then check each sentence that is longer than 25 words and split it.
7. **Run the checks.** Use the `spryker-ci` skill for Vale, markdownlint, the sidebar, and `last_updated`. For a page with tables, callouts, or a new sidebar entry, use the `preview-docs-locally` skill.

## When you rewrite an existing page

- Change the language, not the facts. If a fact looks wrong, tell the user and do not fix it silently.
- Keep headings that other pages link to. If you must rename one, search for links to its anchor first.
- Rewrite only the page or section the user named. Do not edit archived version directories.
- Tell the user what you removed and why, so they can put it back.

## What this skill does not do

- It does not replace the rules in `CLAUDE.md` for front matter, links, tables, and terms. Those still apply.
- It does not decide what a feature does. If the source is unclear, ask.
