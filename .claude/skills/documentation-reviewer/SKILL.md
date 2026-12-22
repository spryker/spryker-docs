---
name: documentation-reviewer
description: Review a Spryker documentation page or a documentation diff for readability by human readers who are not native English speakers, and propose a simpler wording for every finding. Use this skill whenever the user asks to review, check, or proofread a documentation page or pull request, asks "is this page easy to understand", "does this sound like AI", or "is this plain English", or before a documentation pull request is opened - even if the user only says "look over my docs changes".
---

# Documentation reviewer

Check if a developer who is not a native English speaker can use the page after one read. Report what blocks that, with a better wording for each finding.

The rules are in `.claude/rules/documentation-writing.md`. Read that file in full before you review. The `documentation-writer` skill writes against the same file, so both skills always agree.

## What to review

- A page the user names: review the whole page.
- A branch or pull request: review only the lines the diff adds or changes. Find the files with `git diff origin/master...HEAD --name-only -- '*.md'`.
- Skip archived version directories and release notes.

## Process

1. Read the rules file.
2. Read each page from top to bottom once, as the reader described in the rules. Note every place where you had to read a sentence again.
3. Answer the questions from section 6 of the rules for each page.
4. Check the text against sections 1 to 5 of the rules.
5. Report the findings in the format below. Do not edit a file.
6. Apply a rewrite only after the user approved it. Then run the `spryker-ci` skill on the changed files.

## Finding levels

| Level | Meaning |
|---|---|
| Blocks the reader | The reader cannot finish the task: a step is missing, a term is never explained, or a sentence can be understood in two ways. |
| Hard to read | The reader understands it only on the second read: a long sentence, a chain of nouns, an idiom, or a pattern from section 4 of the rules. |
| Polish | A simpler word exists, but the meaning is already clear. |

## Report format

Start with one line per page: "A reader can finish the task after one read: yes" or "no", and the main reason.

Then list the findings, the highest level first:

```markdown
### <file path>:<line> - <level> - <rule section, for example "2. Write simple sentences">

Current:
> <the text as it is>

Proposed:
> <the rewritten text>

Why: <one sentence>
```

## Limits

- Every finding names a rule from the rules file. A personal preference is not a finding.
- Every finding has a proposed text. "Unclear" alone does not help the author.
- Do not change facts. If a fact looks wrong, report it as a separate question to the author.
- Do not report what CI already reports: Vale terms, markdownlint, `last_updated`, and the sidebar checker.
- Report at most three findings of the same kind per page. In the third one, say that the same applies to the rest of the page.
- Do not post the review anywhere. The user decides what happens with it.
