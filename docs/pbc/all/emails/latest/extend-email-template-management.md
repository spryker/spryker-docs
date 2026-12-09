---
title: Extend Email Template Management
description: Learn how Email Template Management resolves and renders email templates, and how to declare mail types, preview data providers, layouts and route access in your project.
last_updated: Dec 9, 2026
template: howto-guide-template
related:
  - title: Email Template Management feature overview
    link: docs/pbc/all/emails/latest/email-template-management-feature-overview.html
  - title: Install the Email Template Management feature
    link: docs/pbc/all/emails/latest/install-the-email-template-management-feature.html
  - title: Extend the visual email builder
    link: docs/pbc/all/emails/latest/extend-the-visual-email-builder.html
---

<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>

{% info_block warningBox "Beta" %}

Email Template Management is in beta. The `spryker/mail-management` module is released as version 0.2.0. The feature is under active development, and there is no backward compatibility guarantee until it reaches a stable release.

{% endinfo_block %}

Email Template Management lets Back Office users change transactional emails without a deployment. The Twig templates your modules ship stay the default and the fallback, and the database stores only the versions that deviate from them. You extend the feature when your project sends its own mail types, needs real records in the preview, brands its emails with a layout, or writes versions in code.

This guide describes the send-time contract, the extension points of the `spryker/mail-management` and `spryker/mail-management-extension` modules, and the behavior you can rely on when something fails. For the concepts, see [Email Template Management feature overview](/docs/pbc/all/emails/latest/email-template-management-feature-overview.html). For block types and designs of the visual builder, see [Extend the visual email builder](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html).

## Prerequisites

Install the feature as described in [Install the Email Template Management feature](/docs/pbc/all/emails/latest/install-the-email-template-management-feature.html). The plugin wiring, schema, navigation and the first `mail-management:scan` run are covered there and are not repeated in this guide.

## How a mail is resolved at send time

At send time, the most specific published version for the store and locale of the mail wins. When no version exists or the version fails, the shipped Twig file renders. With the core default layout `none`, an installed feature without versions changes no existing behavior.

For a mail with the store `DE` and the locale `de_DE`, the resolver considers the following scopes, most specific first. The scope is stored in `spy_mail_template_version.scope_key`.

| ORDER | SCOPE | `scope_key` |
|---|---|---|
| 1 | Store and locale | `store:DE\|locale:de_DE` |
| 2 | Store, any locale | `store:DE\|locale:*` |
| 3 | Any store, locale | `store:*\|locale:de_DE` |
| 4 | Global | `store:*\|locale:*` |
| 5 | Shipped Twig file | - |

A scope of one mail type holds any number of drafts and at most one published version. The status is `draft` or `published`, the `STATUS_DRAFT` and `STATUS_PUBLISHED` constants of `Spryker\Shared\MailManagement\MailManagementConfig`. Only a published version takes part in resolution.

The winning version wins as a whole. A version carries the HTML body, the plain-text body and the subject together. A part that the winning version leaves empty falls back to the shipped default, not to a less specific version.

"One published version per scope" is enforced when a version is written, not when it is resolved. Publishing a version moves the other published version of its scope to draft in the same transaction. Nothing is deleted, so a demoted version can be published again. A published version applies from the moment it is published, because versions have no validity dates.

### Where the store comes from

The resolver reads the store from `MailTemplateBodyRenderRequest.storeName`, then from `MailTransfer.storeName`, then from the current store. The store on the mail must outrank the current store, because a queue worker has one current store but processes mails for many stores. If you build a `MailTransfer` yourself, set `storeName`.

## Rendering contract

A version renders in a `Twig\Environment` that the module builds from the application Twig service, with the same context as a shipped template: the `MailTransfer` object as `mail`. The environment has the application loader chain, options and extensions, plus the filters and functions of the Twig plugins that you wire in `MailManagementDependencyProvider::getTwigPlugins()`. Wire every Twig plugin whose filters your mail templates use there, for example `MoneyTwigPlugin` for `money`.

Within the sandbox policy described below, a version can do what a shipped template does: `extends` a layout, `include` a partial, call `renderCmsBlockAsTwig()` or use `raw`. The module adds three things around the render:

- The `mail_template_sanitize` filter of `MailTemplateTwigPlugin`, which the blocks of the visual builder use to print authored text and URLs.
- Before the render, the glossary translator is bound to the recipient locale, or to the current locale when the mail has none, and restored afterwards. So `trans` translates for the recipient, not for the Back Office user.
- Render errors are mapped to violation types: a `LoaderError` to `template_not_found`, a `SyntaxError` to `syntax_error`, a sandbox `SecurityError` to `sandbox_violation`, and any other `RuntimeError` to `runtime_error`. On the send path, each of them makes the shipped file render instead.

{% info_block warningBox "Trust model" %}

A stored version always renders in the Twig sandbox of the `Twig` module, `Spryker\Shared\Twig\Sandbox\TwigSandboxEnvironmentBuilder`. The `getTwigSandbox*()` methods of `Spryker\Zed\MailManagement\MailManagementConfig` define the policy:

- Methods can be called only on transfer objects, and writers such as `set*`, `add*` and `fromArray()` are refused.
- The `include`, `embed` and `extends` tags are allowed; `import`, `from` and `use` are not. An included template must end with `.twig` and renders in the sandbox too.
- Functions, filters and tests have the same restrictions as CMS block placeholders, for example `template_from_string`, `constant`, `render` and `controller`.
- `map('system')` and every other callable that is not an arrow function is refused.

A restricted call blocks the save. On send, it fails the render, and the shipped file renders instead. The save check inspects every call in the parsed template, including calls in a branch that a sample render never takes. `MailTemplateSandboxSecurityErrorHandler` makes the sandbox throw instead of printing `ACCESS RESTRICTED`, so that text never reaches a customer.

{% endinfo_block %}

## Authorize the Back Office routes

The controllers of the module run no access check of their own, so the Zed route ACL decides what a role may do. Saving a version, the preview and the test send run Twig that a Back Office user wrote, so grant those routes only to roles that are allowed to author mail. The routes and the access each one needs are listed in [Install the Email Template Management feature](/docs/pbc/all/emails/latest/install-the-email-template-management-feature.html#8-grant-access-to-back-office-roles).

## Declare mail types

The mail type catalogue comes from YAML declarations, not from mail type builder plugins. `console mail-management:scan` reads the declarations and stores each mail type in `spy_mail_type`; it never runs a `MailTypeBuilderPluginInterface` builder. Run it after every change to a declaration file. The `--dry-run` option reports what the scan would do without writing anything, and the repeatable `--mail-type` option restricts the scan to the given mail types.

Declarations come from two kinds of files:

- Module files: `resources/mail-management/mail_types.yml` or `resources/mail-management/<name>.mail_types.yml` below a module root. `MailManagementConfig::getMailTypeDeclarationFilePatterns()` finds them below `src/*/*/` and `vendor/*/*/`. The scan fails when no module file exists, so `spryker/mail-management` ships an empty `resources/mail-management/mail_types.yml`.
- Project files: `data/configuration/*mail_types.yml`, for example `data/configuration/mail_management.mail_types.yml`. `MailManagementConfig::getProjectMailTypeDeclarationFilePatterns()` defines the pattern. Project files are optional, and they are merged over the module files.

An invalid declaration is an error: the scan persists nothing, and the command exits with an error code. Malformed YAML, a missing or unsupported `audience`, an unknown field, a field of the wrong type, and an address without a non-empty `email` are all errors. A shipped template file that the Twig loader cannot resolve is a warning: the scan still stores the mail type and lists the missing file in its report.

### Mail type fields

A declaration is keyed by the mail type name, which is the `MailTransfer.type` that a caller sends:

```yaml
{% raw %}
mail_types:
    user password restore:
        audience: back_office_user
        entity_names:
            - User
        html_template: userPasswordResetMail/mail/restore_password.html.twig
        text_template: userPasswordResetMail/mail/restore_password.text.twig
        subject_glossary_key: mail.auth.restore_password.subject
{% endraw %}
```

| FIELD | REQUIRED | DESCRIPTION |
|---|---|---|
| `audience` | Yes | `customer`, `back_office_user` or `merchant_user`, as listed in `MailManagementConfig::SUPPORTED_AUDIENCES` of the `Shared` layer. A customer mail is scoped by store and store locale. A Back Office or Merchant Portal user mail is scoped by Back Office locale only, as returned by `LocaleFacadeInterface::getSupportedLocaleCodes()`. |
| `entity_names` | No | Transfer names without the `Transfer` suffix that the templates render, such as `Customer` or `Order`. The email page shows them in **Technical details**, and the preview offers real records for them. When the list is missing or empty, the scan derives the entities from the `mail.*` roots that the shipped templates reference. |
| `html_template` | No | Twig name of the shipped HTML template. |
| `text_template` | No | Twig name of the shipped plain-text template. |
| `subject_glossary_key` | No | Glossary key of the shipped subject. |
| `label` | No | Back Office label. The default is the mail type name in sentence case. |
| `template_blocks` | No | Keys of the top-level `template_blocks` section that the visual builder offers for this mail type. See [Template blocks](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html#template-blocks). |
| `sender` | No | A map of `email` and an optional `name`. |
| `recipients` | No | A list of addresses, each a map of `email` and an optional `name`. |
| `recipient_bccs` | No | A list of addresses that are always added as BCC. |
| `subject_translation_parameters` | No | A map of glossary placeholders to values, for example `'%reference%'`. |

### Sender, recipients and subject parameters

A declared mail type is sent without its mail type builder plugin, so the declaration must hold everything the builder plugin set. `MailTemplateMailSendStrategyPlugin` applies to every mail type that the scan stored, and the `Mail` module hands such a mail to it before any builder plugin runs. If your project changed the builder plugin of a declared mail type, move that change into your `data/configuration/*mail_types.yml`.

The declared `html_template`, `text_template`, `subject_glossary_key`, `sender`, `recipients` and `subject_translation_parameters` fill only what the caller left empty. `recipient_bccs` is additive: the declared addresses are always added. Each value is a Twig expression rendered against the `mail` variable of the mail being sent, in its locale:

```yaml
{% raw %}
mail_types:
    order shipped mail:
        audience: customer
        html_template: Oms/mail/order-shipped.html.twig
        subject_glossary_key: mail.order.shipped.subject
        sender:
            email: service@example.com
            name: Example Shop
        recipients:
            - email: '{{ mail.order.email }}'
              name: '{{ mail.order.firstName }} {{ mail.order.lastName }}'
        recipient_bccs:
            - email: archive@example.com
        subject_translation_parameters:
            '%reference%': '{{ mail.order.orderReference }}'
{% endraw %}
```

Without a declared or caller sender, the mail gets the default sender of the `MailConstants::SENDER_EMAIL` and `MailConstants::SENDER_NAME` configuration. A value that cannot be rendered, an address that renders empty, and a mail that ends without a recipient are logged as errors. In each of these cases, the mail is not sent (`MailResponse.isSuccess = false`).

Keep a mail type undeclared when its builder plugin sets a value that a declaration cannot express. For example, the BCC of the order invoice mail comes from `SalesInvoiceConfig::getOrderInvoiceBcc()`, so that mail type keeps its builder plugin.

### Declare mail types in a module

A module file extends the declarations of other modules and never overrides them. This keeps module files independent of their load order. The scan merges the module files in the order of the patterns, with the files of each pattern sorted by path:

- A module file can declare a new mail type or a new template block.
- A module file can append entries to `entity_names` and `template_blocks` of a mail type that another module declares. The lists are joined without duplicates.
- A module file can repeat a field that another module declares with the same value, for example the `audience` of the mail type it extends.
- A field that an earlier module file sets to a different value is an error that names the later file and the field, and the scan persists nothing. Change such a field in a project file instead.

```yaml
# vendor/acme/loyalty/resources/mail-management/loyalty.mail_types.yml
template_blocks:
    loyalty_points:
        label: Loyalty points
        html_template: '@Loyalty/Mail/loyalty-points.html.twig'
mail_types:
    order confirmation mail:
        entity_names:
            - LoyaltyAccount
        template_blocks:
            - loyalty_points
    loyalty points expiring mail:
        audience: customer
        html_template: Loyalty/mail/points_expiring.html.twig
        subject_glossary_key: loyalty.mail.points_expiring.subject
```

### Add or change a mail type in your project

Project files are merged over the module files per mail type name, per template block key and per field, so an entry only needs the fields it changes. A project field replaces the declared field, including a list. You can therefore also remove a template block or an entity from a mail type.

```yaml
mail_types:
    order confirmation mail:
        subject_glossary_key: project.mail.order.confirmation.subject
    b2b quote approved mail:
        audience: customer
        entity_names:
            - Quote
        html_template: Project/mail/quote_approved.html.twig
        text_template: Project/mail/quote_approved.text.twig
        subject_glossary_key: project.mail.quote.approved.subject
```

After you change a declaration file, run the scan:

```bash
console mail-management:scan
```

### System emails

The scan sets `spy_mail_type.is_system` (`MailTypeTransfer.isSystem`) to `true` for every mail type it stores. The code owns the existence of a system email, so it cannot be removed in the Back Office. A lock icon marks it on the **Emails** > **Automated emails** list and on the email page.

The scan only adds and updates mail types and never deletes one. A stored mail type that no declaration names anymore stays with its versions and settings, and the scan reports it as a warning. Do not set `is_system` to `false` on a scanned row: the next scan sets it back.

### Variables offered to authors

The variable schema is introspected from `MailTransfer`, minus the paths that `MailManagementConfig::getRedactedVariablePathPatterns()` redacts. The Back Office variable picker narrows the schema to the transfer-typed roots in `entity_names` and the printable scalars of the mail. Booleans and lists of scalars are left out because they do not print as text.

To change what an author sees for a mail type, change its `entity_names`. To hide a field in every mail type, extend the redaction patterns in your `Pyz\Zed\MailManagement\MailManagementConfig`. Redaction applies to the picker and the preview sample data; it does not filter what a version renders.

## Supply real records for the preview

A mail type declaration lists which entities a mail carries; a preview data provider plugin supplies the records of one entity. With a provider, an author can preview an email against a real order or customer instead of sample values. Implement `Spryker\Zed\MailManagementExtension\Dependency\Plugin\MailTemplatePreviewDataProviderPluginInterface` in the module that owns the entity:

```php
<?php

namespace Pyz\Zed\Loyalty\Communication\Plugin\MailManagement;

use Generated\Shared\Transfer\MailTemplatePreviewEntityCollectionTransfer;
use Generated\Shared\Transfer\MailTemplatePreviewEntityCriteriaTransfer;
use Spryker\Zed\Kernel\Communication\AbstractPlugin;
use Spryker\Zed\MailManagementExtension\Dependency\Plugin\MailTemplatePreviewDataProviderPluginInterface;

/**
 * @method \Pyz\Zed\Loyalty\Business\LoyaltyFacadeInterface getFacade()
 */
class LoyaltyAccountMailTemplatePreviewDataProviderPlugin extends AbstractPlugin implements MailTemplatePreviewDataProviderPluginInterface
{
    protected const string ENTITY_NAME = 'LoyaltyAccount';

    public function getEntityName(): string
    {
        return static::ENTITY_NAME;
    }

    public function getMailTemplatePreviewEntityCollection(
        MailTemplatePreviewEntityCriteriaTransfer $mailTemplatePreviewEntityCriteriaTransfer
    ): MailTemplatePreviewEntityCollectionTransfer {
        return $this->getFacade()->getMailTemplatePreviewEntityCollection($mailTemplatePreviewEntityCriteriaTransfer);
    }
}
```

Register the plugin in `Pyz\Zed\MailManagement\MailManagementDependencyProvider::getMailTemplatePreviewDataProviderPlugins()`. The facade method of your module reads the records by the filters of `MailTemplatePreviewEntityConditions`:

- `identifiers`: return the records with these identifiers. Each record read by its identifier carries `MailTemplatePreviewEntity.data`, the record transfer as an array, as complete as a mail of the entity renders it.
- `searchTerm`: narrow in the query by a field a person recognizes, such as a name, an email address or a reference. The picker is an autocomplete and calls the plugin again for every term the author types, so do not load a full result set and trim it.
- `storeName` and `localeName`: narrow by them where the entity is scoped by store or locale.
- `limit`: return at most this many records and query with that bound.

Each `MailTemplatePreviewEntity` carries an `identifier` that the plugin resolves again and a `label` that identifies the record to a person. An identifier that matches nothing returns no record, and the preview keeps sample data for that entity.

When the author picks a record, the module puts its `data` on the `MailTransfer` property whose transfer type is the entity name. `Order` lands on `order`. For a project entity such as `LoyaltyAccount`, your project must add a `LoyaltyAccount`-typed property to the `Mail` transfer.

The module guarantees the following, so your plugin does not have to:

- A provider is asked only for an entity that the previewed mail type declares.
- The records offered per entity are capped by `MailManagementConfig::getPreviewEntityOptionLimit()`, which is the page size of the autocomplete.
- An email that declares several entities gets one picker per entity, and every selection applies to the same preview.
- Real data passes the same redaction patterns as sample data, so a preview does not expose a password reset token or an internal identifier.

The feature ships the following providers. They offer the most recent records first.

| ENTITY | PLUGIN | LANDS ON THE MAIL AS |
|---|---|---|
| `Customer` | `Spryker\Zed\Customer\Communication\Plugin\MailManagement\CustomerMailTemplatePreviewDataProviderPlugin` | `customer` |
| `Order` | `Spryker\Zed\Sales\Communication\Plugin\MailManagement\OrderMailTemplatePreviewDataProviderPlugin` | `order` |

A provider sets only its own entity. If an email declares two related entities, such as an invoice and its order, an author can pick records that do not belong together.

## Declare layouts

A layout is the branded frame around an email: a Twig template that renders the authored body into its `content` block. The Back Office setting of a mail type (`spy_mail_type.layout_name`) chooses the layout. Which layouts exist is project configuration, because the frame is your branding and no core module can name a project template.

Declare the layouts in `Pyz\Zed\MailManagement\MailManagementConfig::getLayouts()`:

```php
<?php

namespace Pyz\Zed\MailManagement;

use Spryker\Shared\MailManagement\MailManagementConfig as SharedMailManagementConfig;
use Spryker\Zed\MailManagement\MailManagementConfig as SprykerMailManagementConfig;

class MailManagementConfig extends SprykerMailManagementConfig
{
    protected const string LAYOUT_NAME_HEADER_AND_FOOTER = 'header_and_footer';

    /**
     * @return array<string, array<string, mixed>>
     */
    public function getLayouts(): array
    {
        return [
            static::LAYOUT_NAME_HEADER_AND_FOOTER => [
                SharedMailManagementConfig::LAYOUT_KEY_LABEL => 'Header and footer',
                SharedMailManagementConfig::LAYOUT_KEY_TEMPLATES => [
                    SharedMailManagementConfig::TEMPLATE_PART_HTML => '@CmsBlock/template/email-template-with-header-and-footer.html.twig',
                    SharedMailManagementConfig::TEMPLATE_PART_TEXT => '@CmsBlock/template/email-template-with-header-and-footer.text.twig',
                ],
            ],
        ];
    }

    public function getDefaultLayoutName(): string
    {
        return static::LAYOUT_NAME_HEADER_AND_FOOTER;
    }
}
```

The layout `none` (`SharedMailManagementConfig::LAYOUT_NAME_NONE`) is always offered and needs no entry. `getDefaultLayoutName()` returns `none` in the core; it applies to every mail type whose `layout_name` is empty.

The renderer applies the following rules:

- The subject is never wrapped.
- A source that declares its own `extends` is already a complete template, so the layout stands aside.
- Each part is rendered first, and its output is placed in the `content` block of the layout. Output that contains a complete HTML document (`<!doctype` or `<html`) is sent as it renders, without the layout.
- The `layoutName` of a version wins; an empty one falls back to the layout of the mail type.
- A part for which the layout names no template renders without a layout, so an HTML-only layout leaves the text part alone.
- The layout also applies to the shipped templates. A part that no version renders is rendered from its shipped file inside the layout of the mail type, so a shipped template holds the content only and needs no `extends`.
- A `layoutName` that the configuration does not declare renders without a layout and logs a warning.

The layout renders in the same mail Twig environment, so `trans`, the CMS block functions and the filters of the wired Twig plugins work inside it. Because the layout is resolved per mail type, an author edits the body alone, without {% raw %}`{% extends %}`{% endraw %} and {% raw %}`{% block content %}`{% endraw %}.

`MailManagementConfig::getCmsBlockTemplateToLayoutMap()` maps the wrapper template of a CMS block to the layout that replaces it. The visual builder reads the map when it opens a mail template that renders a CMS block. A wrapper that the map does not name gives the design no layout, and the builder shows a warning.

## Replace the send path

`Spryker\Zed\MailExtension\Dependency\Plugin\MailSendStrategyPluginInterface` is the seam that the `Mail` module asks first, with the mail as the caller passed it. The first plugin whose `isApplicable()` returns `true` sends the mail in `sendMail()`, and neither the builder plugins nor the mail providers are called. When no plugin applies, the `Mail` module runs the builder plugins and the mail providers as before. A strategy plugin that throws is caught, logged and reported as a failed send.

`MailTemplateMailSendStrategyPlugin` applies to every mail type that the scan stored. It renders the subject, HTML and text parts and sends the result with `SymfonyMailerFacadeInterface::send()`. If your project sends through a mail provider other than `SymfonyMailer`, replace this plugin with your own strategy in `Pyz\Zed\Mail\MailDependencyProvider::getMailSendStrategyPlugins()`.

## Delivery settings

Each mail type carries `isSendingEnabled`, a `layoutName` and its BCC recipient groups (`spy_mail_type_to_mail_recipient_group`). `MailManagementFacadeInterface::updateMailTypeCollection()` writes them and leaves untouched what the request does not carry. `MailTemplateMailSendStrategyPlugin` applies the settings before the mail is rendered:

- A mail type with sending disabled gets `Mail.isSendingSuspended = true`, the mail is not sent, and one info line is logged. The `MailResponse` stays unset, so the flow that triggered the mail, such as a password reset, reports no error to the customer.
- Otherwise, the addresses of the assigned recipient groups are appended to `Mail.recipientBccs`, deduplicated case-insensitively.

## Facade reference

`Spryker\Zed\MailManagement\Business\MailManagementFacadeInterface` provides the following methods:

| METHOD | DESCRIPTION |
|---|---|
| `getMailTypeCollection()` | Returns the catalogue with the delivery settings of each mail type. `MailTypeConditions.isWithVersions` adds the versions without sources, `isWithVariableSchema` adds the variable tree, and `isWithBlockDefinitions` adds the builder block definitions. |
| `getMailTemplateVersionCollection()` | Returns versions by filter, without the precedence chain. `isWithDesign` attaches the stored design. |
| `renderMailTemplateBodyCollection()` | Resolves the effective version and renders the parts of a mail for the send path. Never throws. |
| `createMailTemplateVersionCollection()` | Validates and saves new versions. `isDryRun` validates only. |
| `updateMailTemplateVersionCollection()` | Changes existing versions by ID. A version that carries only an ID and a status publishes or unpublishes it. |
| `deleteMailTemplateVersionCollection()` | Deletes versions by ID. Conditions without an ID are refused, and nothing is deleted. |
| `getMailTemplatePreviewEntityCollection()` | Returns real records for the preview pickers. |
| `renderMailTemplatePreviewCollection()` | Renders unsaved sources or a stored version against sample or real data. `templateParts` limits the render to the listed parts. |
| `sendMailTemplateTestMail()` | Sends one test mail. |
| `updateMailTypeCollection()`, `applyMailTypeSettingToMail()` | Write and apply the delivery settings of a mail type. |
| `getMailRecipientGroupCollection()`, `createMailRecipientGroupCollection()`, `updateMailRecipientGroupCollection()`, `deleteMailRecipientGroupCollection()` | Manage recipient groups. |
| `getMailTemplateEditor()` | Returns the editor state of one scope. See [Read the editor state](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html#read-the-editor-state). |

## Write versions in code

Write versions through `createMailTemplateVersionCollection()` and `updateMailTemplateVersionCollection()`. Both take a `MailTemplateVersionCollectionRequestTransfer` and return a `MailTemplateVersionCollectionResponseTransfer`, so one call carries any number of versions. Which row a save writes depends on what the version carries:

| THE VERSION CARRIES | THE SAVE WRITES |
|---|---|
| No ID, on create | A new version, `published` unless the transfer says `draft`. When a draft of the scope already has the default name, the new name gets the suffix `(2)` or `(3)`, separated by a space. |
| An ID, on create | Nothing. The version is rejected with `id_not_allowed`. |
| An ID, on update | That version. Properties that the transfer leaves `null` keep their stored values, including the status. A version of another mail type, or an ID that does not exist, is rejected with `unknown_version`. |
| No ID, on update | Nothing. The version is rejected with `unknown_version`. |
| A status other than `draft` or `published` | Nothing. The version is rejected with `unknown_status`. |

An update whose version carries none of the content properties (`htmlSource`, `textSource`, `subject`, `layoutName`, `design`, `name`, `store`, `locale`) changes only the status, and no source validation runs. To write the version of a scope from code, read it first and update it by ID, or create a new version when the scope has none. The table has no unique index on mail type and scope, because a scope holds any number of drafts.

`isTransactional` decides what a rejected version does to the other versions of the request:

| `isTransactional` | ON A REJECTED VERSION | RESPONSE ENTITY LIST |
|---|---|---|
| Unset or `true` (default) | Nothing is persisted for any version of the request. | The input versions, unchanged. |
| `false` | Only that version is withheld; the valid versions are persisted. | The full list. Persisted versions carry an `idMailTemplateVersion`, and rejected versions do not. |

Use the default when the versions only make sense together. Use `false` for an importer or a migration, where one broken row must not withhold the valid ones. A single version always writes atomically: its row, its design and the demotion of the previously published version of its scope apply together or not at all.

Every finding in `violations` and `warnings` names its version by `mailType` and `scopeKey`, plus the `templatePart` that the finding is about. A bulk caller can therefore attribute each finding without relying on the order of the request.

## Failure behavior

A transactional email is never lost because content authoring went wrong. The following table lists what happens at send time.

| SITUATION | RESULT |
|---|---|
| No version for a part. | The shipped file renders. |
| A version raises a Twig error at render. | The shipped file renders, one alert is logged with the version ID, and the mail is sent. |
| The rendered subject contains CR or LF, or is longer than `MailManagementConfig::getSubjectMaxLength()`. | The subject of the version is rejected, the shipped glossary subject is used, and the mail is sent. |
| A version calls `renderCmsBlockAsTwig()` for a CMS block that does not exist for the store and locale. | The function throws `MissingCmsBlockException`, the shipped file renders, one alert is logged, and the mail is sent. |
| A shipped file cannot be loaded or rendered. | The error is logged, and the mail is not sent. |
| A declared sender, recipient or subject parameter cannot be rendered, or no recipient remains. | The error is logged, and the mail is not sent (`MailResponse.isSuccess = false`). |
| Sending is disabled for the mail type. | The mail is not sent, and the `MailResponse` stays unset. |
| A version is deleted. | Its design row and the glossary keys of its design are deleted with it. |
| A store or locale is deleted. | The database cascades the versions of that store or locale and their design rows. Their `mail_template.design.*` glossary keys remain as orphans. |

For the save-time behavior of designed versions, see [Validation](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html#validation).

## Next steps

- [Extend the visual email builder](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html)
- [Edit email templates](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html)
