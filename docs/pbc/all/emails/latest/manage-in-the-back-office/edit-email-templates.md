---
title: Edit email templates
description: Learn how to change the wording, subject, layout, and sending of automated emails per store and language in the Back Office.
last_updated: Dec 9, 2026
template: back-office-user-guide-template
related:
  - title: Email Template Management feature overview
    link: docs/pbc/all/emails/latest/email-template-management-feature-overview.html
  - title: Design emails in the visual builder
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html
  - title: Manage recipient groups
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html
---

This document describes how to change [automated emails](/docs/pbc/all/emails/latest/email-template-management-feature-overview.html) in the Back Office: their wording and subject per store and language, the header and footer they are sent in, whether they are sent at all, and who receives a copy. You work on a copy of the email called a *version*. The email that ships with your shop, the *default email*, is never changed, so you can always return to it.

This document covers the HTML editor, where you edit the email as HTML. To build an email from blocks without code, see [Design emails in the visual builder](/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html).

## Prerequisites

To start working with automated emails, go to **Emails&nbsp;<span aria-label="and then">></span> Automated emails**.

Each section contains reference information. Review it before you start, or look up the necessary information as you go through the process.

## Find an email

The **Automated emails** page lists every email your shop sends, such as the order confirmation or the password reset. To find one, do any of the following:

- In the search field of the table, enter a part of the email's name.
- Above the table, select a store, a locale, an audience, or a sending status, and click **Apply filters**. To show all emails again, click **Reset filters**.

To open an email, click **Edit** next to it.

### Reference information: Find an email

![The Automated emails page in the Back Office, with the store, locale, audience and sending status filters above the list of emails](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates/automated-emails.png)

The following table describes the filters and columns of the **List of emails** table:

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| **All stores** | Shows only the emails with a version for the selected store. |
| **All locales** | Shows only the emails with a version for the selected locale. |
| **Any audience** | Shows only the emails sent to **Customer**, **Back Office user**, or **Merchant user**. |
| **Any sending status** | Shows only the emails that are **Live** or the emails with **Sending deactivated**. |
| **Email** | Name of the email. A lock icon marks a *system email*: an email registered by your shop's code, which you can edit but not remove. |
| **Shop & Locale** | One badge per store and locale with a version, for example `DE / de_DE`. **Global** is a version for all stores and all languages. **Default** means that the email has no versions, so every store and language receives the default email. |
| **Status** | **Live** if the email is sent, **Sending deactivated** if sending is turned off. |
| **Last changed** | Date and user of the last change to a version. **Never** if the email has no versions. |
| **Actions** | **Edit** opens the email's page. |

## Review an email

The email's page shows who receives the email and which versions exist, so check it before you change anything. The page has the following parts:

- The summary line under the title: the audience after **Sent to**, the recipient groups that receive a copy after **BCC**, the **System email** mark, and the sending status **Live** or **Sending deactivated**.
- **Technical details** at the end of the summary line: the registered key of the email, the entities it uses, such as `Order` or `Customer`, its layout, the template of each part, and the available variables.
- **Preview Default Email**: opens the email as it is sent today, on the **Preview and test send** page. For details, see [Preview an email and send a test](#preview-an-email-and-send-a-test).
- The **More actions** menu (**...**): turns sending off or on. For details, see [Turn sending off and on](#turn-sending-off-and-on).
- The **Versions**, **Settings**, and **Default Email** tabs, described in the following reference information.

### Reference information: Review an email

![The page of the Customer registration mail in the Back Office, with its recipient, BCC recipient group and sending status at the top and the Versions tab listing a published version for English and a draft for German](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates/email-page.png)

The following table describes the tabs of the email's page:

| TAB | DESCRIPTION |
| --- | --- |
| **Versions** | Lists the versions of the email with their **Name**, the store and language they **Applies to**, their **Status** (**Published** or **Draft**), and when they were **Last edited**. Next to each version, **Edit** opens a menu with **HTML editor** and **Builder**, followed by **Publish** or **Unpublish**, and **Delete**. **Create version** adds a version. The info icon explains **Which version is sent**. |
| **Settings** | The **Layout** and the **BCC recipient groups** of the email, which apply to every store and language. Below them, a **Preview** shows the email with sample data in the selected layout. |
| **Default Email** | The read-only **Subject**, **HTML body**, and **Plain-text body** the email ships with. To change the default email itself, contact your development team. |

## Create a version

A version is your copy of the email for one store and language. Creating it leaves every other store and language unchanged.

1. On the email's page, on the **Versions** tab, click **Create version**.
2. On the **Customise {email name}** page, select a **Store**.
3. Select a **Language**.
4. For **Start from**, select the content your version starts as a copy of.
5. Optional: Enter a **Name**.
6. Click one of the following:
    - **Continue in HTML editor**: opens the HTML editor. Continue with [Change the wording in the HTML editor](#change-the-wording-in-the-html-editor).
    - **Customise in builder**: opens the visual builder. For details, see [Design emails in the visual builder](/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html).

The version is created when you save it for the first time. Until then, nothing is stored.

### Reference information: Create a version

![The Customise page of the Customer registration mail, with the Store, Language, Start from and Name fields and the Continue in HTML editor and Customise in builder buttons](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates/create-version.png)

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| **Store** | Store the version applies to. **All stores** applies it to every store. Emails to Back Office users and merchant users are not tied to a store, so this field is not displayed for them. |
| **Language** | Language the version applies to. **All languages** applies it to every language; in the visual builder, you then write one text per language. For emails to Back Office users and merchant users, the list contains the Back Office languages. |
| **Start from** | **The default email**, or an existing version of this email. |
| **Name** | Name of the version in the **Versions** list. If you leave it empty, the version is named after the email, the store, and the language. Each name can be used once per email. |

**Tips and tricks**

- To change the wording for everyone, select **All stores** and **All languages**. A recipient receives the most specific published version that matches their store and language, so a version for one store and one language overrides a version for all stores. For the full rules, see [Email Template Management feature overview](/docs/pbc/all/emails/latest/email-template-management-feature-overview.html).
- A version for all stores and `de_DE` does not replace a published version for `DE` and `de_DE`. If the `DE` store must show the new text, change that version too.

## Change the wording in the HTML editor

1. On the email's page, on the **Versions** tab, next to the version you want to change, click **Edit**&nbsp;<span aria-label="and then">></span> **HTML editor**.
    If the email has no version for the store and language yet, [create a version](#create-a-version) first.
2. On the **Content** tab, enter a **Subject**.
3. Edit the **HTML body**.
4. Edit the **Plain text body**.
5. Optional: To see the email beside the editor while you type, click **Preview**.
6. Click one of the following:
    - **Save as draft**: stores the version without sending it.
    - **Save and publish**: sends the version from now on, instead of the version that was published for the same store and language.

    The page refreshes with a success message displayed.

To leave the editor, click **Back**. Changes you have not saved are discarded.

### Reference information: Change the wording in the HTML editor

![The HTML editor of the Customer registration mail, with the subject and the HTML body in source mode on the Content tab](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates/html-editor.png)

The following table describes the attributes you enter and select when editing a version in the HTML editor:

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| **Subject** | Subject line of the email. It must be a single line of at most 255 characters. If you leave it empty, the version uses the subject of the default email, translated into the recipient's language. |
| **HTML body** | Body that mail programs display. The editor shows formatted text. Placeholders and template code appear as plain text, and you can edit them directly. |
| **Plain text body** | Body for mail programs that cannot display HTML. Keep it in line with the HTML body, because both are sent. |
| **Layout** | On the **Settings** tab. For details, see [Choose the header and footer](#choose-the-header-and-footer). |

**Tips and tricks**

- If you leave the **HTML body** or the **Plain text body** empty, that part is sent from the default email, inside the layout of the email.
- If the HTML body contains a complete email layout, for example tables or HTML comments for Outlook, the editor shows it as HTML source with the notice `This content contains {element}, which the visual editor cannot show. It is kept unchanged; edit it as HTML here.` Edit the content in that view.
- A version designed in the visual builder can be edited only in the builder. For such a version, the **HTML editor** entry is unavailable, and in the HTML editor, **Open in builder** opens it in the builder.

## Insert customer and order details

Variables insert the recipient's own data, such as the customer's first name, so you do not have to type their names and risk a typo.

1. In the HTML editor, place the cursor where the detail must appear.
2. In the editor toolbar, click **Insert variable**.
3. Select the detail, for example **Customer › First name**.
    The editor inserts the placeholder, for example {% raw %}`{{ mail.customer.firstName }}`{% endraw %}. In the sent email, it is replaced with the recipient's value.

**Tips and tricks**

- For a list, such as the items of an order, the entry inserts a ready-made loop that repeats a line for each item.
- The list contains the details of the entities in **Technical details** on the email's page. Passwords, security tokens, and similar secrets are never offered. If a detail you need is missing, ask your development team to provide it.
- A variable this email does not offer still saves, with a warning that it renders empty.

## Reuse a shared CMS block

A CMS block lets you maintain one piece of content, such as a promotional footer, for many emails. When you edit the block, every email that uses it changes too.

1. In **Content&nbsp;<span aria-label="and then">></span> Blocks**, find the name of the CMS block.
2. In the HTML body, where the content must appear, enter the following line with the name of your block:

    ```twig
    {% raw %}{{ renderCmsBlockAsTwig('my-promo-footer', mail.storeName, mail.locale.localeName, {mail: mail}) }}{% endraw %}
    ```

3. Preview the email to check that the block exists for every store and language the version is sent in.

If the block does not exist for a store and language, the version cannot be rendered there. The recipient then receives the default email, and the problem is logged for your development team.

## Publish and unpublish versions

A store and language can have any number of draft versions but only one published version. Customers receive published versions only, so you can prepare a draft in advance and publish it when it is due.

To publish a version, on the email's page, on the **Versions** tab, click **Publish** next to it. Alternatively, in the top bar of the HTML editor, click **Publish**. The version that was published for the same store and language before is moved to draft, and the success message says so. Nothing is deleted, so you can publish the previous version again later.

To unpublish a version, click **Unpublish** next to it. Recipients now receive the next most specific published version, or the default email.

## Preview an email and send a test

Preview and test sends let you check an email with realistic data before customers receive it. A test send goes through the same mail provider as a real email, so it also proves that the email is delivered.

1. Open the **Preview and test send** page in one of the following ways:
    - On the email's page, click **Preview Default Email** to check the email as it is sent today.
    - In the HTML editor, click **Preview**&nbsp;<span aria-label="and then">></span> **Full preview** to check the saved state of the version, including a draft.
2. Optional: In the **Preview for** row, select a **Store**, a **Locale**, or a record, such as a **Customer** or an **Order**, and click **Apply**.
3. Switch between the desktop and phone width and between **HTML** and **Plain text**.
4. In the **Send a test** pane, for **To**, enter the address the test must go to.
5. Click **Send test**.
    The message `The test mail was sent.` is displayed.

### Reference information: Preview an email and send a test

![The Preview and test send page of the Customer registration mail, with the rendered email on the left and the Send a test pane on the right](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates/preview-and-test-send.png)

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| **Previewing** | Line at the top of the page that names the email or version and the store and language you are previewing. |
| **Store**, **Locale** | Displayed only for a version for all stores or all languages. Selects the store and language the preview and the test send are rendered for. The choice changes what you look at, never the version. If nothing is selected, the defaults from **Configuration&nbsp;<span aria-label="and then">></span> Email Templates&nbsp;<span aria-label="and then">></span> Preview** are used; without those, the first store and its first language. |
| **Customer**, **Order**, or another entity | One selector per kind of data the email uses. **Sample data** keeps placeholder values. The selector shows the 10 most recent records and searches as you type. A real record lets you check, for example, that a long product name does not break the layout. Passwords, tokens, and internal identifiers stay hidden. |
| **To** | Address the test is sent to. It is prefilled with your own address. |

**Tips and tricks**

- A test send built from a real record can be sent only to your own address, because it contains real customer data.
- A test send goes only to the address in **To**. Recipient groups do not receive a copy, and the test is sent even if sending of the email is deactivated.
- Images are shown in the preview only if their address starts with `https:`.
- The preview in the HTML editor renders your unsaved changes as you type and has a tab for each language of a version for all languages. **Full preview** shows the saved version.

## Turn sending off and on

Turning sending off stops an email for every store and language, for example while you rework its content. The content and the versions are kept.

1. On the email's page, click **More actions** (**...**).
2. Click **Deactivate sending**.
    The message `Sending for this email was deactivated. It is silently skipped until it is activated again.` is displayed, and the summary line shows **Sending deactivated**.

To send the email again, click **More actions** (**...**)&nbsp;<span aria-label="and then">></span> **Activate sending**.

## Send copies to recipient groups

A recipient group is a named list of internal addresses, such as your customer service team. Every address of an assigned group receives a blind copy (BCC) of each email sent of this type, in every store and language. To create groups, see [Manage recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html).

1. On the email's page, click the **Settings** tab.
2. For **BCC recipient groups**, select the checkboxes next to the groups that must receive a copy.
    Each group shows its number of addresses and the number of emails that use it.
3. Click **Save settings**.
    The message `The delivery settings were saved.` is displayed.

## Choose the header and footer

The header and footer around an email, such as the logo and the address block, are not part of the version. They come from a *layout*, which your development team configures. You choose which layout an email uses.

To choose the layout of an email:

1. On the email's page, click the **Settings** tab.
2. Select a **Layout**.
    The **Preview** below shows the email with sample data in the selected layout.
3. Click **Save settings**.
    The layout applies to every store and language of the email.

To give one version a different layout, for example a different header for one store:

1. On the **Versions** tab, next to the version, click **Edit**&nbsp;<span aria-label="and then">></span> **HTML editor**.
2. Click the **Settings** tab.
3. Select a **Layout**.
4. Click **Save as draft** or **Save and publish**.

In the visual builder, the layout of a version is on the **Email** tab.

### Reference information: Choose the header and footer

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| **Default layout** | The email uses the standard layout of your project. If the standard layout changes, the email follows. |
| **No layout** | The email is sent exactly as written, without a header and footer. Select it if the body is a complete HTML document with its own header and footer. |
| Other entries | Layouts configured by your development team, for example **Header and footer**. |
| **Same as the email** | Version-level only. The version follows the layout selected on the email's **Settings** tab, including later changes there. |

**Tips and tricks**

- Write the body only. If you paste a complete HTML document into an email that has a layout, the result is a document inside a document. Select **No layout** for that email instead.
- An email that ships as a complete document with its own header and footer looks the same whichever layout you select, and the **Preview** on the **Settings** tab says so. For such an email, the layout applies only to its versions that do not set one.
- You can choose a layout but not change what it looks like. To change a layout, contact your development team.

## Undo a change

There is no version history to restore from. To undo a change, delete the version. The default email is never touched, so deleting your version returns recipients to the next most specific version or to the default email.

1. On the email's page, on the **Versions** tab, next to the version you want to remove, click **Delete**.
2. In the confirmation window, click **Delete**.
    The message `The version was deleted.` is displayed.

If another user already deleted the version, the message `Nothing was deleted: this version no longer exists.` is displayed.

## Troubleshoot saving and sending

When you save in the HTML editor, the email is checked and every problem is shown on the page. The following table describes the messages and how to fix them:

| MESSAGE | CAUSE AND FIX |
| --- | --- |
| `{error} (line {number})` | The template code on the named line is malformed, for example a tag that is not closed. Fix the line. |
| A template, block, or CMS block cannot be found, or an error occurs while rendering | The content refers to something that does not exist for this store and language. Fix the name or remove the reference. |
| `Variable "{name}" is not offered for mail type "{email}". It renders empty unless the mail actually carries it.` | A warning, not an error. The version is saved. Check the variable name, or use **Insert variable**. |
| `Function "{name}" is not allowed.`, `Filter "{name}" is not allowed.`, or `Test "{name}" is not allowed.` | The template code uses a function, filter, or test that emails cannot use for security reasons. Remove it. |
| `Version source is {size} bytes, which exceeds the maximum of 524288 bytes.` | The content is larger than 512 KB. Shorten it, or move shared parts into a CMS block. |
| `A mail subject must not contain a line break.` | Enter the subject on one line. |
| `A version named "{name}" already exists for this email.` | Enter another name. |
| `This version was built with the visual builder; edit it there or delete it to write the template by hand.` | Open the version in the builder. |

If a published version cannot be rendered when an email is sent, the recipient receives the default email and the problem is logged. An automated email is never dropped because of a content problem.

The visual builder runs its own checks. For details, see [Design emails in the visual builder](/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html#save-the-design).

## Next steps

- [Design emails in the visual builder](/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html)
- [Manage recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html)
