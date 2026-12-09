---
title: Email Template Management feature overview
description: Edit the subject and body of transactional emails per store and locale in the Back Office, in a code editor or a visual builder, with the shipped templates as the default and the fallback.
last_updated: Dec 9, 2026
template: concept-topic-template
related:
  - title: Install the Email Template Management feature
    link: docs/pbc/all/emails/latest/install-the-email-template-management-feature.html
  - title: Edit email templates
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html
  - title: Design emails in the visual builder
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html
  - title: Manage recipient groups
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html
  - title: Extend Email Template Management
    link: docs/pbc/all/emails/latest/extend-email-template-management.html
  - title: Extend the visual email builder
    link: docs/pbc/all/emails/latest/extend-the-visual-email-builder.html
---

{% info_block warningBox "Beta" %}

Email Template Management is in beta. The `spryker/mail-management` module is released as version 0.2.0. The feature is under active development, and there is no backward compatibility guarantee until it reaches a stable release.

{% endinfo_block %}

The Email Template Management feature lets content managers change transactional emails in the Back Office, without a code change or a deployment. They edit the subject, the HTML body, and the plain-text body of an email, for one store, one locale, or both. Changes can be prepared as drafts and published when they are ready. The Twig templates that ship with the modules stay the default for every email and are never modified.

The feature rests on one rule: the shipped template is the source of truth, and the database stores only deviations from it. A missing or broken deviation falls back to the shipped template, so the email is still sent. With the default configuration, an installed feature that nobody uses sends the same content as before.

## Mail types

A mail type is one transactional email, such as the order confirmation or the password reset. The module that sends it, or your project, declares the mail type in a declaration file. The `mail-management:scan` console command reads these declarations into a catalogue, which the Back Office lists under **Emails > Automated emails**.

![The Automated emails page in the Back Office, listing every mail type with its scope, status and last change](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/email-template-management-feature-overview/automated-emails.png)

A declaration names the audience of the email, the entities its templates render, its shipped templates, and its subject. Entities are the data an email carries, for example the customer or the order. The audience is **Customer**, **Back Office user**, or **Merchant user**, and it decides how versions are scoped, as described in [Which version a recipient receives](#which-version-a-recipient-receives).

Every mail type the scan registers is a system email. The code owns it, so the Back Office shows it with a lock icon and offers no way to delete it. The scan adds and updates mail types but never deletes one. When a declaration disappears, the scan warns about it, and the stored mail type keeps its versions and settings.

The feature sends declared mail types itself, through the Symfony Mailer module, and their mail type builder plugins no longer run. A mail type without a declaration is not in the catalogue and keeps sending through its [mail type builder plugin](/docs/pbc/all/emails/latest/howto-create-and-register-a-mail-type-builder-plugin.html). The order invoice email and the two Self-Service Portal inquiry emails stay undeclared, because their builder plugins set values that a declaration cannot express. If your project sends emails through a provider other than Symfony Mailer, see [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html).

## Versions, drafts, and published versions

A version replaces the shipped content of one mail type in one scope. It holds the HTML body, the plain-text body, and the subject together, plus an optional layout. A scope is the store and the locale a version applies to. Either can be left open, which means all stores or all locales.

Each version is a draft or published, and only published versions are sent. A scope holds any number of drafts and at most one published version, so you can prepare copy in advance. Publishing a version moves the version that was published in the same scope back to draft. Nothing is deleted, so you can publish the earlier version again. A published version applies from the moment you publish it; there is no scheduling by date.

Deleting a version cannot be undone, because the feature keeps no change history beyond the drafts you keep. Once the published version of a scope is gone, that scope receives the next less specific published version or the shipped template. The shipped template is the state you can always return to.

## Which version a recipient receives

At send time, the feature takes the published version of the most specific scope that matches the store and locale of the email. For an email to the `DE` store in the `de_DE` locale, it checks these scopes in this order:

| ORDER | SCOPE | APPLIES TO |
|---|---|---|
| 1 | Store and locale | The `DE` store in `de_DE` |
| 2 | Store, all locales | The `DE` store in every locale |
| 3 | All stores, locale | Every store in `de_DE` |
| 4 | All stores, all locales | Every email of this mail type |
| 5 | The shipped template | Every email without a published version |

The most specific version wins as a whole. A part it leaves empty, such as the plain-text body, comes from the shipped template, not from a less specific version. This keeps every version a complete document, which is also what the editor shows and saves.

Store scopes let two stores that share a locale send different copy. Glossary translations are keyed by locale only, so without this feature, the `DE` and `AT` stores in `de_DE` would share one text.

The store comes from the email itself, not from the current request, because a queue worker sends emails for many stores. Emails to Back Office users and Merchant Portal users have no store, so their versions are scoped by Back Office locale only.

## Two ways to author a version

Authors write a version in the code editor or design it in the visual builder. Everything after authoring works the same for both: precedence, layouts, preview, test send, delivery controls, and the fallback do not depend on how a version was made.

### The code editor

The code editor shows the Back Office rich-text editor for the HTML body, a plain editor for the text body, and a subject field. The content is Twig, so a version can do what a shipped template does. It prints variables, uses conditions and loops, includes shipped partials, and embeds CMS blocks. A complete email document with tables and Outlook conditional comments opens in the source view of the editor and is saved byte for byte.

### The visual builder

The visual builder lets an author compose an email from rows, columns, and blocks without writing template code. On save, the server compiles the design into the HTML body, the text body, and the subject of the version. The send path renders the compiled template and never reads the design, so a designed version behaves like a hand-written one when it is sent.

![The visual builder with a heading, a text and a button block in the design and the rendered email in the preview pane](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/email-template-management-feature-overview/visual-builder.png)

The builder ships eight block types: **Heading**, **Text**, **Image**, **Button**, **Divider**, **Spacer**, **CMS block**, and **Twig code**. The **Twig code** block is the escape hatch for loops and conditional content that no other block covers. Your project can add its own block types; see [Extend the visual email builder](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html).

A template block places a Twig partial that the shipped templates already include, such as the order details of an order confirmation. Your project declares template blocks and lists the mail types each one is offered for, because only those mail types carry the data that the partial renders. A template block has no settings of its own. It renders your project's version of the partial, so a change to that partial updates every design that places the block. The declarations of the Spryker mail types define one template block, **Order details**, for the order confirmation email and the two order amendment emails.

A display condition shows a block only when a variable has a value, or only when it has none. Use it to hide a sentence that prints a field some recipients do not have. "Has a value" means not empty: an empty string, an empty list, and a missing value all count as no value. A condition names one variable of the email. Conditions on whole rows and conditions that combine several variables are not supported.

The subject has four modes: the shipped subject of the mail type, one text for every locale, one translated text per locale, and Twig. The texts an author types in a design are stored as glossary translations that belong to that design. A translator can also edit them in the glossary, and unsafe markup is removed when the email is sent. Copying a version copies its texts, so editing the copy never changes the original.

The email style sets the font, the font size, the text, heading, button, and background colors, and the side padding for the whole design. Each row can have its own background color and padding.

### Moving between the two modes

The builder can open any email as blocks, including a shipped template or a hand-written version. Headings, texts, images, and buttons in the markup of the shipped templates become blocks, translation keys become texts in each locale, and variable prints become variables. Content without a matching block, such as a loop, stays in a **Twig code** block with its original markup. Content that a shipped template takes from a CMS block is read from that CMS block in each locale.

A designed version is edited in the builder only, so the design and the compiled template never disagree. There is no way back from a design to a hand-written version. To start over by hand, delete the designed version and create a new one in the code editor.

Template code is never the default path in the builder. The **Twig code** block, the Twig subject mode, and **Start from the current template** appear only when **Advanced options** is on.

## Variables

Authors insert the data of an email through **Insert variable**, not by typing variable names. The picker is built from the data structure of the email and narrowed to the entities its mail type declares. It therefore offers the fields that this email carries, such as the first name of the customer. In the code editor, a list such as the order items inserts a ready-made loop. In the builder, variables appear as pills inside texts, and a list needs a **Twig code** block.

Passwords, tokens, and internal identifiers are redacted: the picker and the sample data never offer them. In the code editor, a variable the email does not carry produces a warning on save and renders empty.

## CMS blocks

A version can embed a CMS block with the `renderCmsBlockAsTwig()` call that the shipped templates use. In the builder, the **CMS block** block does the same. You edit the block once under **Content > Blocks**, and every email that embeds it changes.

A CMS block that does not exist for the store and locale of an email makes that part of the version fail to render. The part then falls back to the shipped template, an alert is logged, and the email is still sent. The builder checks the CMS block name when you save, but nothing checks it again when a block is renamed or deleted later.

## Layouts

A layout is the branded header and footer around the body of an email. Your project declares the available layouts in configuration, because the branding belongs to your project's templates. An author picks a layout for a mail type on its **Settings** tab and can choose a different one for a single version. The author then writes the body only.

Shipped templates render inside the layout of the mail type too, so the header and footer apply even to an email nobody edited. A body that is a complete HTML document is sent without the layout, which prevents a document inside a document. Until your project sets a default layout, emails are sent without one. Authors choose layouts but cannot edit them in the Back Office.

## Preview and test send

Preview renders an email for one store and locale, and the author switches between the HTML and the plain-text version. It renders unsaved content, so authors check a change before they save it. Preview uses sample data by default. For customers and orders, an author can pick a real record instead, and the preview renders that record's values. The Customer and Sales modules provide these record pickers, and your project can add pickers for other entities.

When a version applies to all stores or all locales, the preview renders for a store and locale the author picks. The initial choice comes from **Configuration > Email Templates > Preview** in the Back Office.

Test send delivers the previewed email through the real mail transport, so it proves delivery as well as appearance. A test built from real records can be sent only to the email address of the signed-in Back Office user, which keeps customer data out of other inboxes. Test sends keep working while sending of the email is deactivated, and every test send is written to the audit log.

## Delivery controls

Each mail type has two delivery settings that apply in every store and locale:

- **Deactivate sending**: the email is no longer sent. The shop flow that triggers it reports no error to the customer, and each skipped send is written to the audit log.
- **BCC recipient groups**: every address in an assigned group receives a blind copy of each email of that type. A recipient group is a name and a list of addresses, managed under **Emails > Recipient groups**.

Both settings take effect on the send path itself, so they apply no matter which code triggers the email. For the procedure, see [Manage recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html).

## How the feature keeps emails safe and sent

A transactional email is never lost because of a content mistake. A version that fails to render falls back to the shipped template, one alert names the version, and the email is still sent. A rendered subject that contains a line break is replaced by the shipped subject.

Most mistakes are caught on save, not at send time. Syntax errors, templates that cannot be found, and oversized content block the save. Unknown variables produce warnings.

Every version renders in the Twig sandbox. A version reads the data of the email and can include the shipped templates. It cannot call functions that reach the server, such as `template_from_string` or `constant`. The save checks the whole parsed template, so a restricted call is refused even inside a branch that the sample data never reaches.

The feature has no permission model of its own. The Back Office route ACL decides which roles can edit versions, preview, and send tests. Editing, preview, and test send run templates that authors supply, so grant those routes only to roles you trust to author email. The routes are listed in [Install the Email Template Management feature](/docs/pbc/all/emails/latest/install-the-email-template-management-feature.html).

Every saved version and every rejected save is written to the audit log with the user who made it.

## Limits

<div class="width-100">

| LIMIT | VALUE |
|---|---|
| Columns per row | 1 to 3, equal widths |
| Blocks per design | 100 by default |
| Size of a template part, a posted design, or one text | 524,288 bytes by default |
| Formatting in builder texts | Bold, italic, underline, links, and line breaks by default |
| Link and URL schemes in the builder | `http`, `https`, and `mailto` by default |
| Images | Entered as URLs; there is no upload. The preview shows `https` and `data:` images only |
| Fonts | Helvetica, Arial, Verdana, Trebuchet MS, Georgia, Times New Roman |
| Email font size | 12 to 20 pixels |
| Email side padding and row padding | 0 to 48 pixels |

</div>

Your project can change the values marked "by default". See [Extend the visual email builder](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html).

## What the feature does not do

- It is not a marketing automation platform. Campaigns, segmentation, and customer journeys belong to an email service provider, which this feature complements.
- It does not edit storefront pages. The CMS covers those.
- It does not send email from the storefront and adds no Publish and Synchronization resources. Emails render in the back end, which reads the database directly.
- It does not create mail types in the Back Office. Mail types come from declarations only.
- It does not let Merchant Portal users author emails.
- It does not convert arbitrary Twig into blocks without loss. The builder recognizes its own markup and the markup of the shipped templates. Everything else stays in **Twig code** blocks.
- It has no saved row library, change history panel, comments, or co-editing.
- It does not remove the glossary texts of a design when a store or locale is deleted. The versions and designs of that store or locale are deleted, but their glossary keys stay behind.

## Projects that keep email content in CMS blocks

The feature ships no migration, because none is needed. A shipped template that renders a CMS block keeps rendering it, and a published version takes precedence over it. In the builder, **Start from the current template** reads the CMS block of such a template in every locale and turns it into a design.

## Next steps

- [Install the Email Template Management feature](/docs/pbc/all/emails/latest/install-the-email-template-management-feature.html)
- [Edit email templates](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html)
- [Design emails in the visual builder](/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html)
- [Manage recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups.html)
- [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html)
- [Extend the visual email builder](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html)
