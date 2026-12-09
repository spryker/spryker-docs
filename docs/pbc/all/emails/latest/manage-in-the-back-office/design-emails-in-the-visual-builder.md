---
title: Design emails in the visual builder
description: Learn how to build automated emails from rows and blocks, translate their texts, and save them in the visual builder of the Back Office.
last_updated: Dec 9, 2026
template: back-office-user-guide-template
related:
  - title: Email Template Management feature overview
    link: docs/pbc/all/emails/latest/email-template-management-feature-overview.html
  - title: Edit email templates
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html
---

This document describes how to design a version of an [automated email](/docs/pbc/all/emails/latest/email-template-management-feature-overview.html) in the visual builder. In the builder, you build the body and subject of the email from rows and blocks, translate its texts, and preview it without writing template code.

Choosing the store and language of a version, publishing, layouts, full previews, test sends, and deleting a version work as described in [Edit email templates](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html).

## Prerequisites

To start working with automated emails, go to **Emails&nbsp;<span aria-label="and then">></span> Automated emails**, and next to the email you want to design, click **Edit**.

Each section contains reference information. Review it before you start, or look up the necessary information as you go through the process.

## Open the builder

Open the builder in one of the following ways, depending on the version:

- **A new version**: On the **Versions** tab, click **Create version**, select the **Store**, **Language**, and **Start from**, and click **Customise in builder**. For details, see [Create a version](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#create-a-version).
- **A version written in the HTML editor**: Next to the version, click **Edit**&nbsp;<span aria-label="and then">></span> **Builder**. In the HTML editor, **Open in builder** does the same.
- **A version designed in the builder**: Next to the version, click **Edit**&nbsp;<span aria-label="and then">></span> **Builder**.

An email that has not been designed in the builder yet opens as blocks: the headings, texts, images, and buttons of the email as it is sent today, with its texts in every language of the version. Content the builder has no block for, such as a part shown only under a condition that the builder cannot express, a list, or a horizontal line inside a row, opens as a **Twig code** block that keeps it unchanged. Nothing is saved until you save the design.

After you save a version in the builder, you can change its template only in the builder. This keeps the design and the sent email identical. There is no way to turn a designed version back into a hand-written template. To start over by hand, [delete the version](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#undo-a-change) and create it again with **Continue in HTML editor**.

To leave the builder, click **Back**. Unsaved changes, including the undo history, are discarded.

### Reference information: Open the builder

![The Customise in builder page, with the Blocks tab in the tools column, a heading, a text and a button block in the design, and the email preview on the right](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder/visual-builder.png)

The **Customise in builder** page consists of the top bar, the tools column on the left, and the design in the middle.

The following table describes the controls of the top bar:

| CONTROL | DESCRIPTION |
| --- | --- |
| Email name and scope | Name of the email and the store and language of the version. **Change** returns to the **Versions** tab of the email, where you open a version for another store or language. |
| **Editing language** | Displayed if the version is sent in more than one language. Selects the language whose texts you edit. Each entry shows how many texts are missing in that language. |
| **Fix texts** | Displayed while texts are missing. Opens the **Texts** tab. |
| **Undo**, **Redo** | Undo or redo your last change. For details, see [Undo and redo changes](#undo-and-redo-changes). |
| Save state | **Not saved yet**, **Unsaved changes**, or **Saved**. |
| **Preview** | Shows or hides the preview next to the design. For details, see [Preview the design and send a test](#preview-the-design-and-send-a-test). |
| **Send test** | Sends the saved version to an address. For details, see [Preview the design and send a test](#preview-the-design-and-send-a-test). |
| **Save as draft**, **Save and publish** | Save the design. For details, see [Save the design](#save-the-design). |

The following table describes the tabs of the tools column:

| TAB | DESCRIPTION |
| --- | --- |
| **Blocks** | Blocks you can add, the **Advanced options** switch, **Start blank**, and **Start from the current template**. |
| **Settings** | Settings and texts of the selected block or row. |
| **Email** | **Subject**, **Email style**, and **Layout** of the version. |
| **Texts** | **Translations** grid with every text of the design in every language. |

## Lay out the email

An email consists of rows. Each row has one to three columns of equal width, and each column holds blocks.

1. To add a row, below the design, click **Row**, **Row with 2 columns**, or **Row with 3 columns**.
2. To add a block, do one of the following:
    - Hover between two blocks and click **+**.
    - On the **Blocks** tab, click the block.
    - Drag the block from the **Blocks** tab to its place in the design.
3. To edit a text, click it in the design and type.
4. To move a block, drag it to another place.
5. To rearrange a row, in its toolbar, click **Move up** or **Move down**. To change its number of columns, select a number in **Columns**.
6. To remove a row, in its toolbar, click **Delete**.

The design shows the structure with your texts, not the finished email. To see what the recipient receives, use the [preview](#preview-the-design-and-send-a-test).

A design holds at most 100 blocks. When the limit is reached, the **Blocks** tab shows `The design has reached its block limit.` and you cannot add more blocks. To save space, move shared content into a CMS block.

### Reference information: Lay out the email

The **Blocks** tab groups the blocks under **Content**, **Layout**, and, with **Advanced options** on, **Advanced**. Your project can offer more or fewer blocks than listed in the following table. A block that shows email-specific data, such as **Order details**, is offered only for the emails that carry that data.

| BLOCK | DESCRIPTION | SETTINGS |
| --- | --- | --- |
| **Heading** | A heading on one line. | **Heading**, **Level** (**Heading 1** to **Heading 3**), **Alignment**, **Text colour**. |
| **Text** | Formatted text with bold, italic, underline, line breaks, and links. | **Text**, **Alignment**, **Text colour**. |
| **Image** | An image from a web address. | **Image URL**, **Alternative text**, optional **Link URL**, **Width in pixels** (1 to 600), **Alignment**. |
| **Button** | A button that opens a link. | **Label**, **Link URL**, **Background colour**, **Text colour**, **Alignment**. |
| **CMS block** | Shared content, such as a promotional footer, maintained in **Content&nbsp;<span aria-label="and then">></span> Blocks**. When you edit the CMS block, every email using it changes too. | **CMS block for HTML**, **CMS block for text**. |
| **Order details** | The order reference, grand total, order date, billing address, and shipping addresses, the way your shop's order emails show them. Offered for the order confirmation and order amendment emails. | None. |
| **Divider** | A horizontal line. | **Colour**, **Thickness in pixels** (1 to 8). |
| **Spacer** | Empty space. | **Height in pixels** (4 to 120). |
| **Twig code** | Template code for content the other blocks cannot express. Listed only with **Advanced options** on. For details, see [Use advanced options](#use-advanced-options). | **HTML Twig**, **Text Twig**. |

A row has **Row settings** with a **Background colour** and a **Padding**.

The plain-text version of the email is generated from the same design: headings and texts as text, a button as its label followed by its link, an image as its alternative text, and a divider as a line of dashes. You do not maintain it separately.

## Edit a block

1. In the design, click the block.
    The **Settings** tab opens with the settings and texts of the block.
2. Change the settings, such as the alignment, colors, sizes, or links.
    Settings are the same in every language.
3. Enter the texts of the block.
    Each text field is marked with the language code of the language selected in **Editing language**. To fill another language, switch the language in the top bar, or use the **Texts** tab.
4. Optional: To insert a detail of the recipient, such as the customer's first name, place the cursor in a text field and select the detail from **Insert variable**.
    The detail appears as a pill. The recipient's own value is sent in its place.

### Reference information: Edit a block

The text field of a **Text** block has the following toolbar:

| CONTROL | DESCRIPTION |
| --- | --- |
| **Bold**, **Italic**, **Underline** | Format the selected words. |
| **Link** | Adds a link to the selected words. The link address must start with `http:`, `https:`, or `mailto:`. Any other address is refused with `This link address is not allowed.` |
| **Edit link**, **Open link**, **Remove link** | Change, open, or remove the link at the cursor. |
| **Insert variable** | Inserts a detail of the recipient as a pill. |

**Tips and tricks**

- To add a line break, press <kbd>Enter</kbd>.
- Pasted content arrives as plain text, without the formatting of the page you copied it from.
- Images are shown in the preview only if their address starts with `https:`.
- A color setting left on **Same as the email** follows the **Email style**. To override it for one block, select a color on the block.
- Lists, such as the items of an order, need a **Twig code** block.

## Show a block only when a detail is present

Display conditions show a block only to the recipients it applies to. For example, show a **Contact merchant** button only when the merchant has a link, or a text block with a merchant's comment only when there is one.

1. In the design, click the block.
2. On the **Settings** tab, for **Show this block**, select a condition.
3. If you selected a condition other than **Always**, select the **Variable** the condition checks.
    The block shows the condition in the design, for example `Shown only when merchantUrl has a value`.

### Reference information: Show a block only when a detail is present

| CONDITION | DESCRIPTION |
| --- | --- |
| **Always** | The block is always shown. This is the default. |
| **Only when a variable has a value** | The block is shown only if the selected detail is not empty. |
| **Only when a variable has no value** | The block is shown only if the selected detail is empty, for example for content that replaces a missing detail. |

**Tips and tricks**

- An empty text counts as no value.
- The preview uses sample data, so a conditional block is shown in the preview whenever the sample contains that detail.
- When you open an existing email, a part that the template shows only when a detail is empty or not empty opens as its own blocks with the condition already set. A part with any other condition opens as a **Twig code** block.

## Set the subject

1. At the top of the design, click **Subject**.
    The **Email** tab opens.
2. Select how the subject is set.
3. Depending on your selection, enter the subject.

### Reference information: Set the subject

| OPTION | DESCRIPTION |
| --- | --- |
| **Subject of the shipped template** | The standard subject of the email is sent. There is nothing to enter. |
| **Same text in every language** | One subject for every language. It can contain variables. |
| **Translated text** | One subject per language. Each must be on one line. |
| **Twig code** | A subject written as template code. Listed only with **Advanced options** on, or if the subject already is template code that no other option can express. |

## Set the email style

The email style defines the look of the whole email, so you do not have to set the font and colors on every block.

1. In the tools column, click the **Email** tab.
2. In **Email style**, select the **Font** and enter the **Text size**.
3. Select the **Text colour**, **Heading colour**, **Button colour**, and **Background colour**.
4. Enter the **Side padding**.
5. Optional: Select a **Layout** to choose the header and footer of the version. For the options, see [Choose the header and footer](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#choose-the-header-and-footer).

**Text size** accepts 12 to 20 pixels, and **Side padding** accepts 0 to 48 pixels.

## Translate the texts

The **Texts** tab shows every text of the design in all languages at once, so you can find and fill missing translations.

1. In the tools column, click the **Texts** tab.
    The **Translations** grid lists every text of the design in rows and every language of the version in columns. A red **Missing** badge marks every cell that would prevent saving.
2. Click a cell.
    The block is selected in that language.
3. On the **Settings** tab, enter the missing text.

The languages are fixed by the version: its own language if it has one. Otherwise, emails to Back Office users use the Back Office languages, and other emails use the languages of the version's store, or of every store for a version for all stores.

**Tips and tricks**

- A required text, such as a heading or a button label, needs a value in every language.
- An optional text, such as the alternative text of an image or a text block, must be either empty in every language or filled in every language.
- The texts of a design belong to that design. A version started from another version gets its own copy of the texts, and deleting a version deletes its texts.
- Translators can also change the texts of a design in the glossary. Unsafe formatting is removed when the email is sent.

## Undo and redo changes

To undo or redo a change, click **Undo** or **Redo** in the top bar, or use the keyboard shortcuts while no text field is focused:

| ACTION | WINDOWS AND LINUX | MACOS |
| --- | --- | --- |
| Undo | <kbd>Ctrl</kbd>+<kbd>Z</kbd> | <kbd>Cmd</kbd>+<kbd>Z</kbd> |
| Redo | <kbd>Ctrl</kbd>+<kbd>Y</kbd> or <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> | <kbd>Cmd</kbd>+<kbd>Y</kbd> or <kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>Z</kbd> |

Inside a text field, the same keys undo your typing in that field instead. Consecutive typing in one field and language counts as one step. The history is kept until you leave the page. To undo a saved version, see [Undo a change](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#undo-a-change).

## Start over

To replace the whole design, on the **Blocks** tab, click one of the following:

- **Start blank**: clears the design.
- **Start from the current template**: replaces the design with the version's current template as blocks, the same way an email opens that has not been designed yet, including its subject. Displayed only if the current template can be converted.

If the design is not empty, confirm the replacement. You can undo it until you leave the page.

## Use advanced options

Advanced options give you template code where the blocks cannot express what you need. Use them only if you know the email's template code, because what you enter is sent exactly as written.

On the **Blocks** tab, turn on **Advanced options**. The following becomes available:

- The **Twig code** block under **Advanced**.
- The **Twig code** option of the subject.
- **Start from the current template** for a template that converts only into a single **Twig code** block.

A design that already contains template code opens with **Advanced options** on. The switch changes only what the page offers, never the design.

## Preview the design and send a test

The preview shows the subject and the email as the recipient sees them, rendered from your unsaved design with sample data.

1. In the top bar, click **Preview**.
2. Optional: Switch between the desktop and phone width, and between **HTML** and **Plain text**.
3. Optional: If the version is for all languages, select the language tab above the preview.
    The preview refreshes shortly after you stop editing. To refresh it at once, click **Refresh preview**.

To send a test:

1. Save the design. A test send uses the saved version, not your unsaved changes.
2. In the top bar, click **Send test**.
3. In the **Send a test to your inbox** window, check the address. It is prefilled with your own address.
4. Click **Send test**.
    The message `The test mail was sent.` is displayed.

To preview the version with a real customer or order, click **Full preview** in the preview, or **More options** in the **Send a test to your inbox** window. For details, see [Preview an email and send a test](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#preview-an-email-and-send-a-test).

A text that is empty in the previewed language shows its translation key in the preview. The preview does not check for missing translations; saving does.

## Save the design

1. In the top bar, click one of the following:
    - **Save as draft**: stores the design without sending it.
    - **Save and publish**: sends the design from now on. The version that was published for the same store and language before is moved to draft.
2. If the design does not pass the checks, the message `The design was not saved. Fix the issues below and save again.` is displayed. The affected blocks carry a badge with the number of issues. Click a block to see its issues on the **Settings** tab, fix them, and save again.

The builder first checks for empty texts and names them, for example `Heading is empty in de_DE.`. Then the server checks the rest of the design. If any check fails, nothing is saved, and the previously saved version stays as it was.

After a successful save, the builder stays open on the saved version. Reopening the version later shows the design as you saved it.

### Reference information: Save the design

The following table describes the common reasons a save is refused:

| MESSAGE | WHAT TO DO |
| --- | --- |
| `{text} is empty in {locale}.` | Fill the text, or empty the optional text in every language. |
| `{text} is required.` | Fill the setting. |
| `{text} must be at least {minimum}.`, `{text} must be at most {maximum}.`, or `{text} must be a whole number.` | Enter a whole number in the allowed range. |
| `{text} is not an allowed link address.` | Enter a link that starts with `http:`, `https:`, or `mailto:`. |
| `{text} uses the unknown variable {variable}.` | Remove the pill. The email does not carry that detail. |
| `The condition of this block uses the unknown variable {variable}.` | For **Show this block**, select a variable this email carries, or select **Always**. |
| `{text} refers to the CMS block {name}, which does not exist.` | Select a CMS block that exists in every store and language the version is sent in. |
| `The block type {type} is not available.` | Remove the block. It was made for another email, or your development team removed it. |
| `The subject must be a single line.` | Enter the subject on one line. |
| `The design has {count} blocks; at most 100 are allowed.` | Remove blocks, or move shared content into a CMS block. |
| A syntax error, or a function, filter, or test that is not allowed, in a **Twig code** block | Fix or remove the code in the named block. A function that is not allowed is refused even inside a condition that is never true. |
| `Your session has ended. Sign in again in another browser tab, then save again here.` | Sign in to the Back Office in another tab, then save again in the builder. Your design is kept. |

## Next steps

- [Edit email templates](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html)
- [Manage recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html)
