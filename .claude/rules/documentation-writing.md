---
paths:
  - "docs/**/*.md"
  - "_includes/**/*.md"
description: When writing, rewriting or reviewing a documentation page, write for a human reader in plain English. Most readers are not native English speakers.
---

# Documentation writing rules

These rules are the single source for the `documentation-writer` and `documentation-reviewer` skills. They add to the "Documentation Standards" section of `CLAUDE.md`; they do not replace it.

## Who reads the documentation

- Developers at customers and partners, and Spryker's own developers.
- Most of them are not native English speakers. Many read with a translation tool.
- They open a page because they have a task. They scan first and read in detail only where they need to.

A page is good when this reader can finish the task after one read.

## 1. Start with the reader

- Before you write, answer these questions: Who reads this page? What do they want to do? What do they already know?
- The first paragraph says what the reader can do with the page. Do not start with history, with internal design, or with "This document describes".
- Order the page by what the reader does, not by how the code is structured.
- Leave out what the reader does not need for the task. A complete list of everything in the code is not a goal. Link to reference pages for the rest.
- Give one example for each new concept. An example is easier to understand than a definition.

## 2. Write simple sentences

- One idea per sentence. Aim for 20 words or fewer. Split every sentence that is longer than 25 words.
- Use the order subject, verb, object. Put a condition first: "If the cart is empty, the plugin returns an error."
- Use active voice, present tense, and "you".
- Do not put a clause inside a clause. Do not use parentheses for information the reader needs.
- Keep small words such as "that", "the", and "a". "Check that the file exists" is easier to translate than "Check the file exists".
- Do not chain more than two nouns. Write "the configuration of the plugin stack that validates the cart", not "the cart validation plugin stack configuration".
- Use "must" for what is required and "can" for what is optional. Avoid "should" and "may", because readers cannot tell if the step is required.

## 3. Use simple words

Use the common word when two words mean the same.

| Do not write | Write |
|---|---|
| utilize, leverage | use |
| facilitate, enable you to, allow you to | let you, or "you can" |
| in order to | to |
| prior to, subsequent to | before, after |
| in case of, in the event that | if |
| a number of, multiple | several, or the exact number |
| perform, carry out, execute (a task) | do, run |
| terminate | stop, end |
| via | through, with |
| e.g., i.e., etc. | for example, that is, and so on |

- Do not use idioms or metaphors. Write "by default", not "out of the box". Write "internally", not "under the hood". Write "at runtime", not "on the fly". Write "general rule", not "rule of thumb".
- Do not use humor, sayings, or references to a culture.
- Do not use marketing words such as "seamless", "powerful", "robust", "comprehensive", or "simply". Delete them; the sentence stays true.
- Use one term for one thing on the whole page. If you call it "store" once, do not call it "shop" later.
- Write an abbreviation out the first time you use it on a page.
- Prefer a single verb to a phrasal verb when one exists: "find" for "figure out", "remove" for "get rid of". Established technical terms such as "set up" and "log in" stay.

## 4. Remove the signs of text written for machines

Text written by an AI model often reads like notes for another AI model. Remove these patterns:

- A list where every item starts with a bold label and a colon. Write sentences, or use a table when the items have the same fields.
- Bullets for everything. Use a list for steps and for items of the same kind. Use paragraphs to explain a reason or a connection.
- Sentences that only announce: "This section describes", "It is important to note that", "Let's look at". Start with the content.
- A summary at the end that repeats the page.
- A sentence built around an em dash, or with several of them. Write two sentences.
- Groups of three adjectives, and contrasts such as "not only X, but also Y".
- A class, module, or configuration name used as the explanation. First say in plain words what the thing does, then give its name.
- An identifier the reader cannot know, such as an internal phase, ticket, or project name.
- Tables or lists that cover every case in the code when the reader needs two of them.
- A heading for every two lines of text.

## 5. Write procedures the reader can follow

- Number the steps. One action per step. Start each step with a verb.
- Before the steps, say in one sentence why the reader does this.
- After a step that changes something, say what the reader sees when it worked.
- Say in which file and at which place each code example belongs. A code example must work when the reader copies it.
- State prerequisites before the first step, not inside a later step.

## 6. Final read

Read the finished page once as a developer who is not a native speaker and who has never seen the feature. The page passes when every answer is "yes":

1. Do the title and the first paragraph tell me what I can do with this page?
2. Can I understand each sentence on the first read, without reading it again?
3. Does every sentence have 25 words or fewer?
4. Is every new term explained or linked the first time it appears?
5. Does every step tell me exactly what to do and what I see afterward?
6. Is there nothing on the page that I do not need for the task?
7. Are all patterns from section 4 gone?

## Example

Before:

```markdown
The module leverages a comprehensive plugin-based architecture — enabling seamless extensibility. Key capabilities:

- **Validation:** Robust pre-check plugin stack execution prior to cart persistence.
- **Extensibility:** Project-level plugin registration via the dependency provider.
```

After:

```markdown
You can add your own checks that run before a cart is saved. Each check is a plugin.

To add a check:

1. Create a plugin that implements `CartPreCheckPluginInterface`.
2. Register the plugin in `CartDependencyProvider::getCartPreCheckPlugins()`.

When a check fails, the cart is not saved and the customer sees the error message of the plugin.
```
