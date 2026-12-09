---
title: Extend the visual email builder
description: Learn how to add block types and template blocks to the visual email builder, and how designs are converted, stored, translated, validated and compiled into Twig.
last_updated: Dec 9, 2026
template: howto-guide-template
related:
  - title: Email Template Management feature overview
    link: docs/pbc/all/emails/latest/email-template-management-feature-overview.html
  - title: Install the Email Template Management feature
    link: docs/pbc/all/emails/latest/install-the-email-template-management-feature.html
  - title: Extend Email Template Management
    link: docs/pbc/all/emails/latest/extend-email-template-management.html
  - title: Design emails in the visual builder
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html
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

The visual email builder is the block authoring mode of an email template version, next to the code editor. You extend it when your project needs a block that the shipped blocks do not cover, or when a module wants to offer one of its Twig partials as a block.

A design is compiled into Twig when it is saved, and the send path renders only the compiled Twig. So the precedence, layouts, rendering contract and failure behavior described in [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html) apply to designed versions unchanged. This guide covers what happens before that point: block types, template blocks, conversion of existing templates, the design document, its texts and its validation.

## Prerequisites

Install the feature as described in [Install the Email Template Management feature](/docs/pbc/all/emails/latest/install-the-email-template-management-feature.html). The block plugin stack and the shipped block plugins are wired there.

## How a design becomes a template

A design is a JSON document per version, stored in `spy_mail_template_design`, and its texts live in the glossary under keys that the design owns. On save, the module runs three steps:

1. `MailTemplateDesignValidator` checks the structure and bounds of the design.
2. `MailTemplateDesignCompiler::compile()` sanitizes the property values and turns the design into the `htmlSource`, `textSource` and `subject` of the version.
3. The regular version validation runs on that Twig.

The palette, the validator and the compiler all read the same plugin stack: `MailManagementDependencyProvider::getMailTemplateBlockPlugins()`, plus the template blocks that the mail type declares. No block catalogue exists in the configuration.

## Add a block type

A block type is a plugin that implements `Spryker\Zed\MailManagementExtension\Dependency\Plugin\MailTemplateBlockPluginInterface`. The interface declares two methods: `getDefinition()` describes the block for the builder, and `compile()` turns one block of a design into Twig. The Back Office renders the palette entry and the settings form from the definition, so a new block type needs no frontend code.

The following plugin adds a notice block: a rich text on a colored background. Place it in your project, for example in `src/Pyz/Zed/MailManagement/Communication/Plugin/MailManagement/`:

```php
<?php

namespace Pyz\Zed\MailManagement\Communication\Plugin\MailManagement;

use Generated\Shared\Transfer\MailTemplateBlockCompilationTransfer;
use Generated\Shared\Transfer\MailTemplateBlockCompileRequestTransfer;
use Generated\Shared\Transfer\MailTemplateBlockCompileResponseTransfer;
use Generated\Shared\Transfer\MailTemplateBlockDefinitionTransfer;
use Generated\Shared\Transfer\MailTemplateBlockPropertyDefinitionTransfer;
use Generated\Shared\Transfer\MailTemplateBlockPropertyTransfer;
use Spryker\Zed\Kernel\Communication\AbstractPlugin;
use Spryker\Zed\MailManagementExtension\Dependency\Plugin\MailTemplateBlockPluginInterface;

class NoticeMailTemplateBlockPlugin extends AbstractPlugin implements MailTemplateBlockPluginInterface
{
    protected const string BLOCK_TYPE = 'notice';

    protected const string PROPERTY_NAME_CONTENT = 'content';

    protected const string PROPERTY_NAME_BACKGROUND_COLOR = 'backgroundColor';

    protected const string PROPERTY_NAME_TEXT_COLOR = 'textColor';

    protected const string PROPERTY_NAME_PADDING = 'padding';

    protected const string STYLE_NAME_TEXT_COLOR = 'textColor';

    protected const string HTML_FORMAT = '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;width:100%%;"><tr><td style="padding:%dpx;background-color:%s;font-family:%s;font-size:%dpx;line-height:1.5;color:%s;">%s</td></tr></table>';

    public function getDefinition(): MailTemplateBlockDefinitionTransfer
    {
        return (new MailTemplateBlockDefinitionTransfer())
            ->setType(static::BLOCK_TYPE)
            ->setLabel('Notice')
            ->setIcon('fa-info-circle')
            ->setStagePresentation(static::STAGE_PRESENTATION_TEXT)
            ->addPropertyDefinition(
                (new MailTemplateBlockPropertyDefinitionTransfer())
                    ->setName(static::PROPERTY_NAME_CONTENT)
                    ->setType(static::PROPERTY_TYPE_RICH_TEXT)
                    ->setLabel('Text')
                    ->setIsRequired(true),
            )
            ->addPropertyDefinition(
                (new MailTemplateBlockPropertyDefinitionTransfer())
                    ->setName(static::PROPERTY_NAME_BACKGROUND_COLOR)
                    ->setType(static::PROPERTY_TYPE_COLOR)
                    ->setLabel('Background color')
                    ->setIsRequired(true)
                    ->setDefaultValue('#fff4e5'),
            )
            ->addPropertyDefinition(
                (new MailTemplateBlockPropertyDefinitionTransfer())
                    ->setName(static::PROPERTY_NAME_TEXT_COLOR)
                    ->setType(static::PROPERTY_TYPE_COLOR)
                    ->setLabel('Text color')
                    ->setIsRequired(false)
                    ->setStyleName(static::STYLE_NAME_TEXT_COLOR),
            )
            ->addPropertyDefinition(
                (new MailTemplateBlockPropertyDefinitionTransfer())
                    ->setName(static::PROPERTY_NAME_PADDING)
                    ->setType(static::PROPERTY_TYPE_NUMBER)
                    ->setLabel('Padding in pixels')
                    ->setIsRequired(true)
                    ->setDefaultValue('16')
                    ->setMinimum(0)
                    ->setMaximum(48),
            );
    }

    public function compile(
        MailTemplateBlockCompileRequestTransfer $mailTemplateBlockCompileRequestTransfer
    ): MailTemplateBlockCompileResponseTransfer {
        $content = (string)$this->findProperty($mailTemplateBlockCompileRequestTransfer, static::PROPERTY_NAME_CONTENT)?->getExpression();

        if ($content === '' || $mailTemplateBlockCompileRequestTransfer->getTemplatePart() === static::TEMPLATE_PART_TEXT) {
            return $this->createCompileResponse($content);
        }

        $mailTemplateDesignStyleTransfer = $mailTemplateBlockCompileRequestTransfer->getStyleOrFail();

        return $this->createCompileResponse(sprintf(
            static::HTML_FORMAT,
            (int)$this->findProperty($mailTemplateBlockCompileRequestTransfer, static::PROPERTY_NAME_PADDING)?->getValue(),
            (string)$this->findProperty($mailTemplateBlockCompileRequestTransfer, static::PROPERTY_NAME_BACKGROUND_COLOR)?->getValue(),
            (string)$mailTemplateDesignStyleTransfer->getFontFamily(),
            (int)$mailTemplateDesignStyleTransfer->getFontSize(),
            (string)$this->findProperty($mailTemplateBlockCompileRequestTransfer, static::PROPERTY_NAME_TEXT_COLOR)?->getValue(),
            $content,
        ));
    }

    protected function findProperty(
        MailTemplateBlockCompileRequestTransfer $mailTemplateBlockCompileRequestTransfer,
        string $propertyName
    ): ?MailTemplateBlockPropertyTransfer {
        foreach ($mailTemplateBlockCompileRequestTransfer->getProperties() as $mailTemplateBlockPropertyTransfer) {
            if ($mailTemplateBlockPropertyTransfer->getName() === $propertyName) {
                return $mailTemplateBlockPropertyTransfer;
            }
        }

        return null;
    }

    protected function createCompileResponse(string $source): MailTemplateBlockCompileResponseTransfer
    {
        return (new MailTemplateBlockCompileResponseTransfer())
            ->setMailTemplateBlockCompilation((new MailTemplateBlockCompilationTransfer())->setSource($source));
    }
}
```

Add `new NoticeMailTemplateBlockPlugin()` to `Pyz\Zed\MailManagement\MailManagementDependencyProvider::getMailTemplateBlockPlugins()`, next to the shipped block plugins.

Block types are keyed by `type`. Of two plugins with the same type, the later one in the stack wins, so keep every type unique. A template block key that equals the type of a registered block plugin is a scan error.

The shipped block plugins, such as `Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\TextMailTemplateBlockPlugin`, build their markup with `MailTemplateBlockCompiler`. That class is internal to the `MailManagement` module, so a project block declares its own constants and builds its own markup, as in the example.

{% info_block warningBox "Removing a block plugin" %}

When you remove a block plugin while designs still use its block type, the builder cannot open those designs and reports them as unreadable. The versions keep sending their compiled templates. Remove a block plugin only after the versions that use it are deleted or replaced.

{% endinfo_block %}

### The block definition

`getDefinition()` returns a `MailTemplateBlockDefinitionTransfer`:

| PROPERTY | DESCRIPTION |
|---|---|
| `type` | Unique across the registered block plugins. A design stores it as the `type` of a block. |
| `label` | Label in the **Blocks** and **Settings** tabs of the builder. The Back Office translator translates it. |
| `icon` | Font Awesome class, such as `fa-hand-pointer`. |
| `stagePresentation` | How the canvas draws the block: one of the `STAGE_PRESENTATION_*` constants of the interface, `text`, `image`, `button`, `divider`, `spacer` or `placeholder`. |
| `propertyDefinitions` | One `MailTemplateBlockPropertyDefinitionTransfer` per property. |

The canvas is structural, and the preview shows the real rendering. That is why the set of stage presentations is closed and a project block picks one of the six. The `text` presentation edits the first text property in place and reads the `align` and `textColor` properties if the block has them.

Each property definition carries `name`, `type`, `label`, `isRequired` and `defaultValue`, and depending on its type, `choices` or `minimum` and `maximum`. A color property can set `styleName` to `textColor`, `headingColor` or `buttonColor`. While its value is empty, the property takes that setting of the email style that the author chooses for the whole email.

### Property types

The type of a property is one of the `PROPERTY_TYPE_*` constants of `MailTemplateBlockPluginInterface`. The type decides where the value is stored and how it is sanitized:

| CONSTANT | VALUE | STORED IN | SANITIZED AS |
|---|---|---|---|
| `PROPERTY_TYPE_RICH_TEXT` | `rich_text` | Glossary, per locale | Rich-text allowlist at render. |
| `PROPERTY_TYPE_PLAIN_TEXT` | `plain_text` | Glossary, per locale | Escaped at render. |
| `PROPERTY_TYPE_URL` | `url` | Design document | The URL scheme is checked at render, and a URL with a scheme outside `MailManagementConfig::getDesignAllowedLinkSchemes()` renders empty. |
| `PROPERTY_TYPE_COLOR` | `color` | Design document | Must match `^#[0-9a-fA-F]{6}$`, otherwise the default value is used. |
| `PROPERTY_TYPE_NUMBER` | `number` | Design document | Integer clamped to `minimum` and `maximum`, otherwise the default value is used. |
| `PROPERTY_TYPE_CHOICE` | `choice` | Design document | Must be a member of `choices`, otherwise the default value is used. |
| `PROPERTY_TYPE_CMS_BLOCK` | `cms_block` | Design document | Compiled into an escaped string literal. |
| `PROPERTY_TYPE_TWIG` | `twig` | Design document | Twig syntax and sandbox policy checked per block on save. |

`TRANSLATABLE_PROPERTY_TYPES` lists the rich and plain text types. It is the only declaration of which texts a block owns in the glossary, and the compiler ignores a translatable value inside the `properties` of the design document.

### The compile contract

`compile()` is called once per template part. It returns a `MailTemplateBlockCompileResponseTransfer` whose `mailTemplateBlockCompilation` property holds a `MailTemplateBlockCompilationTransfer`, and its `source` is the Twig of the block for that part. An empty `source`, or a response without a compilation, leaves the block out of that part.

The `MailTemplateBlockCompileRequestTransfer` carries the following:

- `templatePart`: `TEMPLATE_PART_HTML` (`html`) or `TEMPLATE_PART_TEXT` (`text`).
- `blockId`: the ID of the block in the design.
- `style`: the resolved email style, a `MailTemplateDesignStyleTransfer` with a ready CSS font stack in `fontFamily`, `fontSize`, `textColor`, `headingColor`, `buttonColor`, `backgroundColor` and `padding`.
- `properties`: one `MailTemplateBlockPropertyTransfer` per defined property, already sanitized.

A property carries its content either in `expression` or in `value`, depending on its type:

| PROPERTY TYPE | `value` | `expression` |
|---|---|---|
| Rich text, plain text | Empty | {% raw %}`{{ '<glossary key>'\|trans\|mail_template_sanitize('<mode>', {...}) }}`{% endraw %}, with the sanitize mode of the template part. Empty when the text is empty in every locale. |
| URL | Empty | {% raw %}`{{ (...)\|mail_template_sanitize('url')\|e('html_attr') }}`{% endraw %} in the HTML part, without {% raw %}`\|e('html_attr')`{% endraw %} in the text part. Empty when no URL is set. |
| CMS block | Empty | {% raw %}`{{ renderCmsBlockAsTwig('<name>', mail.storeName, mail.locale.localeName, {mail: mail}) }}`{% endraw %}, or empty when no CMS block is set. |
| Twig | Empty | The Twig source, verbatim. |
| Color, number, choice | The sanitized value | Empty |

A plugin must follow these rules:

- Concatenate markup around `expression` tags and sanitized `value`s. Never put author text into the source yourself, and never escape or interpolate an `expression`: it is already escaped, sanitized and translated for the template part.
- Inline only color, number and choice values. They are the only values that `MailTemplateDesignPropertySanitizer` narrows to a safe shape.
- For the HTML part, emit table-based markup with inline styles, one table cell around the markup of the block. The compiler builds the rows and columns.
- For the text part, emit no markup. Return an empty `source` to leave the block out of a part.

The text expressions end in the `mail_template_sanitize` filter, whose output is marked as safe HTML, so Twig autoescaping does not escape it a second time. `MailTemplateTwigPlugin` registers the filter on the mail Twig environment. Its modes are `rich_html`, `rich_text`, `plain_html`, `plain_text` and `url`.

Rich text is sanitized three times: in the editor, on save, and at render. The render check matters because a glossary value can also be changed in the **Glossary** screen. The elements that rich text can keep come from `MailManagementConfig::getDesignRichTextAllowedElements()`. The server sanitizer drops a disallowed element together with its content.

## Template blocks

A template block offers an existing Twig partial as a builder block without a block plugin. Use it when a module owns a partial that a mail renders, such as the order details table. You declare it in the `template_blocks` section of a mail type declaration file and list it under the mail types that can render it:

```yaml
{% raw %}
template_blocks:
    order_details:
        label: Order details
        icon: fa-shopping-cart
        html_template: '@Oms/Mail/order-details.html.twig'
        text_template: '@Oms/Mail/order-details.text.twig'
mail_types:
    order confirmation mail:
        entity_names:
            - Order
        template_blocks:
            - order_details
{% endraw %}
```

A template block takes the fields `label`, `icon`, `html_template` and `text_template`. `label` defaults to the key, and `icon` defaults to `fa-puzzle-piece`. A module declares template blocks in its own `resources/mail-management/<name>.mail_types.yml`, and a project adds or changes them in `data/configuration/*mail_types.yml`. For the merge rules of these files, see [Declare mail types](/docs/pbc/all/emails/latest/extend-email-template-management.html#declare-mail-types).

For every template block that a mail type lists, `MailTemplateBlockPluginResolver::resolveMailTemplateBlockPlugins()` appends a `TemplateIncludeMailTemplateBlock` to the registered block plugins. It has the key as `type`, the `placeholder` stage presentation and no properties. Its `compile()` returns exactly {% raw %}`{% include '<template>' %}`{% endraw %} for the template part, or an empty source when the part has no template. This has the following consequences:

- What every design shows is your project override of the partial, because the block compiles to an include.
- The partial must be self-contained and render its own outer table, so that a converted template and a design place it the same way.
- A template block is offered, saved and converted only for the mail types that list it. The builder refuses a design that places it on another mail type, and the compiler skips such a block.

To make the converter recognize a section of a shipped template as a template block, write that section as the same include, on its own line at the top level of the template. The converter compares a top-level include, whitespace-normalized, with what each block without properties compiles to for the mail type. A section that differs stays a Twig code block.

## Convert a source into a design

When the builder opens a version without a design, the module converts its HTML source into a design, so a conversion never loses content. `MailManagementFacadeInterface::getMailTemplateEditor()` runs the conversion for the builder; there is no separate facade method.

The converter takes a `MailTemplateDesignConversionRequestTransfer` with `htmlSource`, `subject`, `mailType`, `storeName` and `localeNames`. The source can also be a CMS block shim: a source that is exactly one `renderCmsBlockAsTwig()` call and nothing else. The converter returns a `MailTemplateDesignConversionResponseTransfer` with `design`, `layoutName`, `errors`, and `warnings` for missing translations, and persists nothing. `layoutName` is the layout that the CMS block wrapper maps to in `MailManagementConfig::getCmsBlockTemplateToLayoutMap()`, or `null` to keep the current layout.

Every fragment that the parser does not recognize becomes a Twig code block of its original markup. Without `mailType`, no data block and no display condition is recognized.

The converter applies the following rules:

- Translation parameters convert only when every value is a `mail` path, or such paths joined with string literals by `~`. A literal that contains `%` keeps the fragment as Twig code, because it could otherwise inject a placeholder.
- A top-level {% raw %}`{% if <test> %}...{% endif %}`{% endraw %} converts its content and sets a display condition on every resulting block when the test is `mail.<path> is not empty` or `mail.<path> is empty` on one printable variable of the mail type. Every other test stays Twig code, because a display condition compiles to exactly these two tests. To make a template open with conditional blocks, put the `if` at the top level around complete blocks, not inside a table cell.
- The subject converts to the mode that sends it. No subject, or {% raw %}`{{ '<key>' | trans }}`{% endraw %} of the subject key of the mail type, is `shipped`. A translated text, with or without variable parameters, is `translated`. Words and `mail` variables only is `literal`. Anything else stays `twig`.

## The design document

`MailTemplateDesign.document` is a JSON document with schema version 1 (`MailTemplateDesignCompiler::SCHEMA_VERSION`):

```json
{
  "schemaVersion": 1,
  "subject": { "mode": "translated" },
  "rows": [
    { "id": "r1", "columns": [
      { "id": "c1", "blocks": [ { "id": "b1", "type": "text", "properties": { "align": "left" } } ] },
      { "id": "c2", "blocks": [ { "id": "b2", "type": "image", "properties": { "src": "https://example.com/a.png", "width": "300" } } ] }
    ] }
  ]
}
```

The document follows these rules:

- `rows` are in order. Each row has one to three `columns` of equal width, and each column holds any number of `blocks`.
- IDs are generated by the client, match `^[a-z0-9]{1,16}$`, and are unique across rows, columns and blocks. They are part of glossary keys, so they stay stable for the life of a block.
- `properties` holds non-translatable values only.
- A block can carry `condition` with `variable`, a path without `%` and without the `mail.` root, and `operator`, `hasValue` or `hasNoValue`. The compiler wraps both parts of the block in {% raw %}`{% if mail.<path> is not empty %}`{% endraw %} or {% raw %}`{% if mail.<path> is empty %}`{% endraw %}.
- `subject.mode` is `shipped`, `literal`, `translated` or `twig`. The `literal` and `twig` modes carry `value`.
- The root and each row can carry `style`, an object of email or row style settings. `MailManagementConfig::getDesignStyleDefaults()` defines the defaults of the email style.
- An unknown `schemaVersion` is refused. Stored documents are not migrated in place.

### Transport format

The builder posts the design in the hidden `design` field of `MailTemplateVersionForm`:

```json
{
  "document": { "schemaVersion": 1, "subject": { "mode": "translated" }, "rows": [] },
  "translations": {
    "b1.content": { "de_DE": "Hallo %customer.firstName%,", "en_US": "Hello %customer.firstName%," },
    "subject": { "de_DE": "Ihre Bestellung", "en_US": "Your order" }
  }
}
```

`MailTemplateDesignDataTransformer` maps the field to a `MailTemplateDesignTransfer`. `document` is passed on as the raw JSON string. Each translation becomes a `MailTemplateDesignTranslation` with `blockId`, `propertyName`, `localeName` and `value`; `blockId` is `null` for the subject. The transport is capped at `MailManagementConfig::getSourceMaxLengthBytes()`. A value that the transformer cannot read becomes a form error, so save and preview refuse it before the facade is called. The client never names a glossary key.

## Texts and glossary keys

The texts of a design are stored in the glossary under the following keys:

| TEXT | GLOSSARY KEY |
|---|---|
| Block property | `mail_template.design.<mail type slug>.<design key>.<block id>.<property name>` |
| Translated subject | `mail_template.design.<mail type slug>.<design key>.subject` |

The slug is the mail type name in lowercase, with every run of characters outside `[a-z0-9]` replaced by `-`, and cut to 64 characters. It helps you find keys in the **Glossary** screen; the design key makes them unique. The design key is assigned on save: a save that replaces a designed version keeps its key, and every other save gets a new random key. A `designKey` that the client sends is always overwritten.

`MailTemplateDesignWriter` runs in the transaction of the version save. It writes the design row, creates or updates the glossary key and its translation for every non-empty locale, and removes the translations that the author cleared. Then it removes the keys of the design that this save did not write. A text that is empty in every locale has no key and compiles to nothing. If the glossary write fails, the whole save is rolled back and reported as `design_glossary_write_failed`.

A placeholder in a text is `%path%`, where `path` is a variable path without the `mail.` root, up to 10 segments, matched by `MailTemplateDesignCompiler::PATTERN_PLACEHOLDER`. A `%` that starts or ends a two-digit hexadecimal escape is not read as a placeholder, so percent-encoded text such as `%C3%BC` stays intact. The `mail_template_sanitize` filter substitutes placeholders at render, not `trans`. A placeholder that names a group or a list of values renders nothing and logs a warning; to show such a value, add a Twig code block.

### Locales a design must be translated into

`MailTemplateDesignReader` decides the locales of the translation grid, in this order of precedence:

1. The locale of the version.
2. For a mail type whose audience is not store-scoped, the Back Office locales returned by `LocaleFacadeInterface::getSupportedLocaleCodes()`.
3. The locales of the store of the version.
4. Every locale assigned to a store.

The translated subject follows the same rule. The builder requires a required text, or an optional text filled in any locale, in every grid locale. The server does not check this.

## Validation

`createMailTemplateVersionCollection()` and `updateMailTemplateVersionCollection()` run the same validation, and `isDryRun` runs it without persisting anything. For a version with a design, `MailTemplateDesignValidator::validate()` checks the following, on save and in the preview:

- The size of the design and the shape of the document: `rows`, `columns` and `blocks` must be JSON lists.
- The number of blocks, at most `MailManagementConfig::getDesignMaxBlockCount()`, and at most three columns per row (`MailTemplateDesignValidator::MAX_COLUMN_COUNT`).
- The ID pattern and the uniqueness of IDs.
- That no Twig code block and no Twig subject uses a key with the reserved `mail_template.design.` prefix.
- That the locale of every translation belongs to the locales of the version.

On save, the validator also refuses a block whose type no block plugin offers for the mail type, checks the Twig syntax of each block, and checks Twig code blocks and a Twig subject against the Twig sandbox policy. The preview skips a block of an unknown type and logs a warning instead.

Only a valid design is compiled. The source checks then run on the compiled Twig. For a design, they are limited to length and Twig syntax, because the compiled output is not hand-written. A design that compiles to nothing is reported as `missing_source`. What an author may enter, including CMS block names and placeholders, is validated by the builder in the browser only.

Design violations carry `mailType` and `scopeKey` like every other finding, plus `blockId` and `localeName` where they apply. The types are constants of `Spryker\Shared\MailManagement\MailManagementConfig`:

| CONSTANT | VALUE | RAISED FOR |
|---|---|---|
| `VIOLATION_TYPE_DESIGN_INVALID_DOCUMENT` | `design_invalid_document` | Malformed JSON, an unknown schema version, a wrong shape, too many blocks, more than three columns in a row, an invalid or duplicate ID, or a block type that no block plugin offers for the mail type. |
| `VIOLATION_TYPE_DESIGN_MANAGED` | `design_managed` | A save without a design onto a designed version. |
| `VIOLATION_TYPE_DESIGN_RESERVED_GLOSSARY_KEY` | `design_reserved_glossary_key` | A hand-written source, a Twig code block or a Twig subject that uses the `mail_template.design.` prefix. |
| `VIOLATION_TYPE_DESIGN_GLOSSARY_WRITE_FAILED` | `design_glossary_write_failed` | Every designed version of a request whose glossary write was rolled back. |

A refused design persists nothing: not the version, not the design and no glossary key. The compiler records no line ranges per block. A finding that the regular validation raises on the compiled Twig therefore names the version and the template part, not the block.

## Read the editor state

`MailManagementFacadeInterface::getMailTemplateEditor()` is a read of one scope, used by the code editor, the builder and the preview. It decides what the editor starts from: a stored version by ID, a copy of a requested version, the version of the scope, or the shipped templates. Set `isForBuilder` to also get what only the builder needs: the conversion of the current source, the block and style definitions, and the CMS block names.

```php
use Generated\Shared\Transfer\MailTemplateEditorConditionsTransfer;
use Generated\Shared\Transfer\MailTemplateEditorCriteriaTransfer;

$mailTemplateEditorTransfer = $mailManagementFacade->getMailTemplateEditor(
    (new MailTemplateEditorCriteriaTransfer())->setMailTemplateEditorConditions(
        (new MailTemplateEditorConditionsTransfer())
            ->setMailType($mailType)
            ->setStoreName($storeName)
            ->setLocaleName($localeName)
            ->setIdMailTemplateVersion($idMailTemplateVersion)
            ->setIsForBuilder(true),
    ),
);
```

The `MailTemplateEditorTransfer` returns the starting version in `mailTemplateVersion`, with `isSeededFromDefault` and `isShippedSubject`. `design.localeNames` always holds the grid locales of the scope. For a version with a design, `design` also holds the `document`, the `schemaVersion` and the `translations` of those locales; otherwise `document` is `null`. An unknown mail type returns an error. A version ID of another mail type returns the same error as an ID that does not exist. The read therefore reveals nothing about the designs of other mail types.

The builder holds no copy of a server rule. `BuilderController::indexAction()` renders one JSON bootstrap element built by `MailTemplateBuilderBootstrapReader`. It carries the block definitions, the style definitions, the variables, the design, the CMS block names, the rich-text and link-scheme allowlists, and the limits. Change a rule on the server, for example in `MailManagementConfig`, and the builder follows it on the next page load.

## Next steps

- [Design emails in the visual builder](/docs/pbc/all/emails/latest/manage-in-the-back-office/design-emails-in-the-visual-builder.html)
- [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html)
