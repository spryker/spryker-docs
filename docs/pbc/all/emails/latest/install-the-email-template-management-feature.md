---
title: Install the Email Template Management feature
description: Learn how to install the Email Template Management feature, including the visual email builder, in your Spryker project.
last_updated: Dec 11, 2026
template: feature-installation-guide-template
label: early-access
related:
  - title: Email Template Management feature overview
    link: docs/pbc/all/emails/latest/email-template-management-feature-overview.html
  - title: Extend Email Template Management
    link: docs/pbc/all/emails/latest/extend-email-template-management.html
  - title: Extend the visual email builder
    link: docs/pbc/all/emails/latest/extend-the-visual-email-builder.html
  - title: Edit email templates
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html
---

This document describes how to install the [Email Template Management feature](/docs/pbc/all/emails/latest/email-template-management-feature-overview.html). The feature lets Back Office users change transactional emails per store and language, in a code editor or in a visual builder, without a deployment. It sends every declared mail type from its published version or, when no version applies, from the Default Template.

The feature is Back Office only. It adds no Storefront component, no Glue API resource, and no Publish and Synchronize resource, so this guide has no frontend section.

## Prerequisites

Install the required features:

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | [Install the Spryker Core feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-spryker-core-feature.html) |
| Mailing and Notifications | {{page.release_tag}} | [Install the Mailing and Notifications feature](/docs/pbc/all/emails/latest/install-the-mailing-and-notifications-feature.html) |
| CMS | {{page.release_tag}} | [Install the CMS feature](/docs/pbc/all/content-management-system/latest/base-shop/install-and-upgrade/install-features/install-the-cms-feature.html) |

## Install feature core

Follow the steps below to install the Email Template Management feature core. The code editor and the visual builder ship in the same two modules, so one installation covers both.

### 1) Install the required modules

Install the required modules using Composer:

```bash
composer require spryker/mail-management:"^0.2.0" --update-with-dependencies
```

`spryker/mail-management` raises the minimum versions of the modules it builds on, among them `spryker/mail` ^4.16.0, `spryker/mail-extension` ^1.1.0, `spryker/symfony-mailer` ^1.7.0, `spryker/twig` ^3.36.0, `spryker/gui` ^5.14.0, and `spryker/cms-block` ^3.13.0. The `--update-with-dependencies` option updates them. The editor uses only frontend libraries that `spryker/gui` already ships, so the feature adds no third-party package.

The preview data provider plugins that you register in [Set up behavior](#4-set-up-behavior) ship with `spryker/customer` and `spryker/sales`. If your project does not have `CustomerMailTemplatePreviewDataProviderPlugin` and `OrderMailTemplatePreviewDataProviderPlugin` yet, update both modules:

```bash
composer update spryker/customer spryker/sales
```

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| MailManagement | vendor/spryker/mail-management |
| MailManagementExtension | vendor/spryker/mail-management-extension |

{% endinfo_block %}

### 2) Set up the database schema and transfer objects

The feature stores the catalog of mail types, the authored versions, the visual builder designs, and the recipient groups in five new tables. The `spy_mail_template_version` table refers to `spy_store`, `spy_locale`, and `spy_user`, which Spryker Core provides.

Apply the database schema changes and generate the transfer objects:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied in the database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_mail_type | table | created |
| spy_mail_template_version | table | created |
| spy_mail_template_design | table | created |
| spy_mail_recipient_group | table | created |
| spy_mail_type_to_mail_recipient_group | table | created |

Make sure the following changes have been applied in transfer objects:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| MailType | class | created | src/Generated/Shared/Transfer/MailTypeTransfer |
| MailTypeTemplateBlock | class | created | src/Generated/Shared/Transfer/MailTypeTemplateBlockTransfer |
| MailTemplateVersion | class | created | src/Generated/Shared/Transfer/MailTemplateVersionTransfer |
| MailTemplateDesign | class | created | src/Generated/Shared/Transfer/MailTemplateDesignTransfer |
| MailTemplateDesignTranslation | class | created | src/Generated/Shared/Transfer/MailTemplateDesignTranslationTransfer |
| MailRecipientGroup | class | created | src/Generated/Shared/Transfer/MailRecipientGroupTransfer |
| MailTemplateViolation | class | created | src/Generated/Shared/Transfer/MailTemplateViolationTransfer |
| MailTemplateBlockDefinition | class | created | src/Generated/Shared/Transfer/MailTemplateBlockDefinitionTransfer |
| MailTemplateBlockPropertyDefinition | class | created | src/Generated/Shared/Transfer/MailTemplateBlockPropertyDefinitionTransfer |
| MailTemplateBlockCompileRequest | class | created | src/Generated/Shared/Transfer/MailTemplateBlockCompileRequestTransfer |
| MailTemplateBlockCompileResponse | class | created | src/Generated/Shared/Transfer/MailTemplateBlockCompileResponseTransfer |
| MailTemplatePreviewEntity | class | created | src/Generated/Shared/Transfer/MailTemplatePreviewEntityTransfer |
| MailTemplatePreviewEntityCollection | class | created | src/Generated/Shared/Transfer/MailTemplatePreviewEntityCollectionTransfer |
| MailTemplatePreviewEntityCriteria | class | created | src/Generated/Shared/Transfer/MailTemplatePreviewEntityCriteriaTransfer |
| MailTemplateScanRequest | class | created | src/Generated/Shared/Transfer/MailTemplateScanRequestTransfer |
| MailTemplateScanResponse | class | created | src/Generated/Shared/Transfer/MailTemplateScanResponseTransfer |
| Mail.isSendingSuspended | property | created | src/Generated/Shared/Transfer/MailTransfer |
| MailTemplate.renderedBody | property | created | src/Generated/Shared/Transfer/MailTemplateTransfer |

{% endinfo_block %}

### 3) Add Zed translations

The module ships the Back Office labels, block names, and editor texts in English and German in `vendor/spryker/mail-management/data/translation/Zed/`. The Zed translator reads these files through `TranslatorConfig::getCoreTranslationFilePathPatterns()`. Generate a new translation cache for Zed:

```bash
console translator:generate-cache
```

### 4) Set up behavior

The feature hooks into three places. The `Mail` module sends declared mail types through it, and the console runs its catalog scan. The `MailManagement` module collects the preview data, the visual builder blocks, and the Twig plugins of the mail templates.

#### Send declared mail types through the feature

Without the send strategy plugin, the module has no effect on sent emails. Every mail is built by its mail type builder plugin and rendered by `SymfonyMailer` from its shipped Twig file, as before. With the plugin, the `Mail` module hands every mail of a declared mail type to the feature before any mail type builder plugin runs.

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MailTemplateMailSendStrategyPlugin | Applies to every mail type that `mail-management:scan` registered. Skips the mail when sending is switched off for its mail type, adds the BCC addresses of the assigned recipient groups, renders the subject, HTML, and text parts from the published version of the mail's store and locale or from the Default Templates in the mail type's layout, and sends the result with `SymfonyMailerFacadeInterface::send()`. | The mail type is declared and scanned. See [Declare the mail types and populate the catalog](#5-declare-the-mail-types-and-populate-the-catalog). | Spryker\Zed\MailManagement\Communication\Plugin\Mail |

**src/Pyz/Zed/Mail/MailDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Mail;

use Spryker\Zed\Mail\MailDependencyProvider as SprykerMailDependencyProvider;
use Spryker\Zed\MailManagement\Communication\Plugin\Mail\MailTemplateMailSendStrategyPlugin;

class MailDependencyProvider extends SprykerMailDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\MailExtension\Dependency\Plugin\MailSendStrategyPluginInterface>
     */
    protected function getMailSendStrategyPlugins(): array
    {
        return [
            new MailTemplateMailSendStrategyPlugin(),
        ];
    }
}
```

For a declared mail type, neither the mail type builder plugin nor the mail provider plugins are called. The plugin fills the sender, recipients, templates, and subject from the declaration wherever the caller left them empty. This has two consequences for an existing project:

- Keep your mail type builder plugins registered. Mail types that you do not declare are still built by their builder plugins and sent through the mail providers.
- If your project changed the builder plugin of a mail type that you declare, for example to add a recipient or a subject parameter, move that change into the declaration file from [step 5](#5-declare-the-mail-types-and-populate-the-catalog).

The plugin sends through `SymfonyMailer`. If your project sends through another mail provider, replace this plugin with your own send strategy, as described in [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html).

You verify this plugin after the catalog is populated, in [step 5](#5-declare-the-mail-types-and-populate-the-catalog).

#### Register the catalog scan command

The Back Office lists only the mail types that the `mail-management:scan` command has registered. Register the command:

| COMMAND | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MailManagementScanConsole | Registers the mail types declared in the module and project YAML files in the catalog, creating new rows and updating existing ones. | None | Spryker\Zed\MailManagement\Communication\Console |

**src/Pyz/Zed/Console/ConsoleDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Console;

use Spryker\Zed\Console\ConsoleDependencyProvider as SprykerConsoleDependencyProvider;
use Spryker\Zed\Kernel\Container;
use Spryker\Zed\MailManagement\Communication\Console\MailManagementScanConsole;

class ConsoleDependencyProvider extends SprykerConsoleDependencyProvider
{
    /**
     * @param \Spryker\Zed\Kernel\Container $container
     *
     * @return array<\Symfony\Component\Console\Command\Command>
     */
    protected function getConsoleCommands(Container $container): array
    {
        return [
            new MailManagementScanConsole(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Run `console list mail-management` and make sure the output contains the `mail-management:scan` command.

{% endinfo_block %}

#### Set up the preview, the visual builder blocks, and the mail Twig environment

The `MailManagement` module collects three plugin stacks, and the core dependency provider returns an empty array for each of them:

- The preview data provider plugins let authors preview an email with real customers and orders. Without them, the preview offers sample data only.
- The block plugins make up the **Blocks** tab of the visual builder, and a saved design compiles each block through the plugin of its type. Without them, the **Blocks** tab is empty.
- The Twig plugins add filters to the Twig environment that renders versions and Default Templates. This environment copies every Twig extension of the Zed application, but not the filters and functions that a Twig plugin registers on the application environment directly. The Default Templates use two such filters, `money` and `formatInt`. Without their plugins, the order and gift card emails fail to render and are not sent.

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerMailTemplatePreviewDataProviderPlugin | Offers customers as preview records for mail types that render the `Customer` entity. | None | Spryker\Zed\Customer\Communication\Plugin\MailManagement |
| OrderMailTemplatePreviewDataProviderPlugin | Offers orders as preview records for mail types that render the `Order` entity. | None | Spryker\Zed\Sales\Communication\Plugin\MailManagement |
| HeadingMailTemplateBlockPlugin | Provides the **Heading** block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| TextMailTemplateBlockPlugin | Provides the **Text** block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| ImageMailTemplateBlockPlugin | Provides the **Image** block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| ButtonMailTemplateBlockPlugin | Provides the **Button** block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| DividerMailTemplateBlockPlugin | Provides the **Divider** block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| SpacerMailTemplateBlockPlugin | Provides the **Spacer** block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| CmsBlockMailTemplateBlockPlugin | Provides the **CMS block** block, which renders an existing CMS block. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| TwigCodeMailTemplateBlockPlugin | Provides the **Twig code** block, which holds hand-written Twig. Also enables **Start from the current template** in the builder. | None | Spryker\Zed\MailManagement\Communication\Plugin\MailManagement |
| MoneyTwigPlugin | Adds the `money` filter to the mail Twig environment. | None | Spryker\Zed\Money\Communication\Plugin\Twig |
| NumberFormatterTwigPlugin | Adds the `formatInt` filter to the mail Twig environment. | None | Spryker\Zed\Gui\Communication\Plugin\Twig |

<details>
  <summary>src/Pyz/Zed/MailManagement/MailManagementDependencyProvider.php</summary>

```php
<?php

namespace Pyz\Zed\MailManagement;

use Spryker\Zed\Customer\Communication\Plugin\MailManagement\CustomerMailTemplatePreviewDataProviderPlugin;
use Spryker\Zed\Gui\Communication\Plugin\Twig\NumberFormatterTwigPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\ButtonMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\CmsBlockMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\DividerMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\HeadingMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\ImageMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\SpacerMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\TextMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\Communication\Plugin\MailManagement\TwigCodeMailTemplateBlockPlugin;
use Spryker\Zed\MailManagement\MailManagementDependencyProvider as SprykerMailManagementDependencyProvider;
use Spryker\Zed\Money\Communication\Plugin\Twig\MoneyTwigPlugin;
use Spryker\Zed\Sales\Communication\Plugin\MailManagement\OrderMailTemplatePreviewDataProviderPlugin;

class MailManagementDependencyProvider extends SprykerMailManagementDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\MailManagementExtension\Dependency\Plugin\MailTemplatePreviewDataProviderPluginInterface>
     */
    protected function getMailTemplatePreviewDataProviderPlugins(): array
    {
        return [
            new CustomerMailTemplatePreviewDataProviderPlugin(),
            new OrderMailTemplatePreviewDataProviderPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\MailManagementExtension\Dependency\Plugin\MailTemplateBlockPluginInterface>
     */
    protected function getMailTemplateBlockPlugins(): array
    {
        return [
            new HeadingMailTemplateBlockPlugin(),
            new TextMailTemplateBlockPlugin(),
            new ImageMailTemplateBlockPlugin(),
            new ButtonMailTemplateBlockPlugin(),
            new DividerMailTemplateBlockPlugin(),
            new SpacerMailTemplateBlockPlugin(),
            new CmsBlockMailTemplateBlockPlugin(),
            new TwigCodeMailTemplateBlockPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Shared\TwigExtension\Dependency\Plugin\TwigPluginInterface>
     */
    protected function getTwigPlugins(): array
    {
        return [
            new MoneyTwigPlugin(),
            new NumberFormatterTwigPlugin(),
        ];
    }
}
```

</details>

Consider the following when you adjust the block plugin stack:

- The order of the block plugins is the order of the blocks on the **Blocks** tab.
- To keep authors from placing hand-written Twig in a design, leave out `TwigCodeMailTemplateBlockPlugin`. The builder then does not offer **Start from the current template** either, because that action wraps the current Twig in a **Twig code** block.
- Removing a block plugin from a project that already has designs makes every design that uses its block type unreadable in the builder. The affected versions keep sending their compiled templates. Remove a block plugin only after you delete or replace the versions that use its block type.
- Keep every block type unique. A template block key in a mail type declaration that equals the type of a registered block plugin fails the catalog scan.

Wire only Twig plugins whose filters or functions are registered on the application environment directly. Do not wire a plugin that registers a Twig extension, such as `DateTimeFormatterTwigPlugin` or `CmsBlockTwigExtensionPlugin`. The mail Twig environment already copies that extension, and Twig cannot register an extension twice.

If a mail layout or an email template of your project calls `yves_url()`, also wire `ApplicationTwigPlugin` from `Spryker\Zed\Application\Communication\Plugin\Twig` in `getTwigPlugins()`. This plugin registers `yves_url` on the application environment directly, so the mail Twig environment does not have it. Without the plugin, every email that uses such a layout fails to render and is not sent. For example, a header-and-footer layout that loads its logo with `yves_url('/assets/static/images/email/logo-main.png')` needs this plugin.

You verify these plugins in the Back Office after you build the assets, in [step 9](#9-build-the-back-office-assets).

### 5) Declare the mail types and populate the catalog

The catalog scan does not read the mail type builder plugins. It reads YAML declarations. For each mail type, a declaration names the audience, the entities the templates render, the Default Templates, and the subject glossary key. It also names the sender, the recipients, and the template blocks that the visual builder offers for the mail type. Every module can ship declarations in `resources/mail-management/*mail_types.yml`, and the project files `data/configuration/*mail_types.yml` add mail types or override single fields of declared ones.

The `MailManagement` module ships an empty declaration file. The mail types of the Spryker modules are declared at project level, so your project needs its own declaration file. Create `data/configuration/mail_management.mail_types.yml` with the following content, and remove the mail types of the modules that your project does not use. The scan registers a declared mail type even when its template files are missing and only reports a warning, so unused declarations clutter the Back Office catalog.

The values of `recipients` and `subject_translation_parameters` are Twig expressions over the mail being sent. They reproduce what the shipped builder plugins set. The declaration format and the merge rules are described in [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html).

<details>
  <summary>data/configuration/mail_management.mail_types.yml</summary>

```yaml
{% raw %}
template_blocks:
    order_details:
        label: Order details
        icon: fa-shopping-cart
        html_template: '@Oms/Mail/order-details.html.twig'
        text_template: '@Oms/Mail/order-details.text.twig'
mail_types:
    AVAILABILITY_NOTIFICATION_MAIL:
        audience: customer
        entity_names:
            - AvailabilityNotificationSubscriptionMailData
        html_template: AvailabilityNotification/mail/notification.html.twig
        text_template: AvailabilityNotification/mail/notification.text.twig
        subject_glossary_key: availability_notification_subscription.mail.notification.subject
        recipients:
            - email: '{{ mail.availabilityNotificationSubscriptionMailData.availabilityNotificationSubscription.email }}'
        subject_translation_parameters:
            '%name%': '{{ mail.availabilityNotificationSubscriptionMailData.productName }}'
        template_blocks: []
    AVAILABILITY_NOTIFICATION_SUBSCRIPTION_MAIL:
        audience: customer
        entity_names:
            - AvailabilityNotificationSubscriptionMailData
        html_template: AvailabilityNotification/mail/subscribed.html.twig
        text_template: AvailabilityNotification/mail/subscribed.text.twig
        subject_glossary_key: availability_notification_subscription.mail.subscribed.subject
        recipients:
            - email: '{{ mail.availabilityNotificationSubscriptionMailData.availabilityNotificationSubscription.email }}'
        template_blocks: []
    AVAILABILITY_NOTIFICATION_UNSUBSCRIBED_MAIL:
        audience: customer
        entity_names:
            - AvailabilityNotificationSubscriptionMailData
        html_template: AvailabilityNotification/mail/unsubscribed.html.twig
        text_template: AvailabilityNotification/mail/unsubscribed.text.twig
        subject_glossary_key: availability_notification_subscription.mail.unsubscribed.subject
        recipients:
            - email: '{{ mail.availabilityNotificationSubscriptionMailData.availabilityNotificationSubscription.email }}'
        subject_translation_parameters:
            '%name%': '{{ mail.availabilityNotificationSubscriptionMailData.productName }}'
        template_blocks: []
    CUSTOMER_EMAIL_CHANGE_NOTIFICATION_MAIL:
        audience: customer
        entity_names:
            - Customer
        html_template: CustomerDataChangeRequest/mail/customer_email_change_notification.html.twig
        text_template: CustomerDataChangeRequest/mail/customer_email_change_notification.text.twig
        subject_glossary_key: mail.customer.customer_email_change_notification.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    CUSTOMER_EMAIL_CHANGE_VERIFICATION_MAIL:
        audience: customer
        entity_names:
            - Customer
        html_template: CustomerDataChangeRequest/mail/customer_email_change_verification.html.twig
        text_template: CustomerDataChangeRequest/mail/customer_email_change_verification.text.twig
        subject_glossary_key: mail.customer.customer_email_change_verification.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    CUSTOMER_EMAIL_MULTI_FACTOR_AUTH_MAIL:
        audience: customer
        entity_names:
            - Customer
            - MultiFactorAuth
        html_template: multiFactorAuth/mail/multi_factor_auth_email.html.twig
        text_template: multiFactorAuth/mail/multi_factor_auth_email.text.twig
        subject_glossary_key: mail.multi_factor_auth.email.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    GIFT_CARD_DELIVERY_MAIL:
        audience: customer
        entity_names:
            - Customer
            - GiftCard
        html_template: giftCardMailConnector/mail/gift_card_delivery.html.twig
        text_template: giftCardMailConnector/mail/gift_card_delivery.text.twig
        subject_glossary_key: mail.giftCard.delivery.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    USER_EMAIL_MULTI_FACTOR_AUTH_MAIL:
        audience: back_office_user
        entity_names:
            - MultiFactorAuth
            - User
        html_template: multiFactorAuth/mail/multi_factor_auth_email.html.twig
        text_template: multiFactorAuth/mail/multi_factor_auth_email.text.twig
        subject_glossary_key: mail.multi_factor_auth.email.subject
        recipients:
            - email: '{{ mail.user.username }}'
              name: '{{ mail.user.firstName }} {{ mail.user.lastName }}'
        template_blocks: []
    company status mail:
        audience: customer
        entity_names:
            - Company
            - Customer
        html_template: company-mail-connector/mail/company_status.html.twig
        text_template: company-mail-connector/mail/company_status.text.twig
        subject_glossary_key: mail.company.status.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    company user invitation mail:
        audience: customer
        entity_names:
            - Company
            - CompanyUserInvitation
        html_template: company-user-invitation/mail/invitation.html.twig
        text_template: company-user-invitation/mail/invitation.text.twig
        subject_glossary_key: mail.company.user.invitation.subject
        recipients:
            - email: '{{ mail.companyUserInvitation.email }}'
              name: '{{ mail.companyUserInvitation.firstName }} {{ mail.companyUserInvitation.lastName }}'
        template_blocks: []
    customer registration confirmation mail:
        audience: customer
        entity_names:
            - Customer
        html_template: customer/mail/customer_registration_token.html.twig
        text_template: customer/mail/customer_registration_token.text.twig
        subject_glossary_key: mail.customer.registration.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    customer registration mail:
        audience: customer
        entity_names:
            - Customer
        html_template: customer/mail/customer_registration.html.twig
        text_template: customer/mail/customer_registration.text.twig
        subject_glossary_key: mail.customer.registration.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    customer restore password:
        audience: customer
        entity_names:
            - Customer
        html_template: customer/mail/customer_restore_password.html.twig
        text_template: customer/mail/customer_restore_password.text.twig
        subject_glossary_key: mail.customer.restore_password.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    customer restored password confirmation:
        audience: customer
        entity_names:
            - Customer
        html_template: customer/mail/customer_reset_password_confirmation.html.twig
        text_template: customer/mail/customer_reset_password_confirmation.text.twig
        subject_glossary_key: mail.customer.restore_password_confirmation.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    gift card usage mail:
        audience: customer
        entity_names:
            - Customer
            - GiftCard
        html_template: giftCardMailConnector/mail/gift_card_usage.html.twig
        text_template: giftCardMailConnector/mail/gift_card_usage.text.twig
        subject_glossary_key: mail.giftCard.usage.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    merchant notification of merchant relation request creation:
        audience: merchant_user
        entity_names:
            - Merchant
            - MerchantRelationRequest
        html_template: merchantRelationRequestMerchantPortalGui/mail/merchant_notification_of_merchant_relation_request_creation.html.twig
        text_template: merchantRelationRequestMerchantPortalGui/mail/merchant_notification_of_merchant_relation_request_creation.text.twig
        subject_glossary_key: merchant_relation_request.mail.trans.merchant_notification.subject
        recipients:
            - email: '{{ mail.merchant.email }}'
              name: '{{ mail.merchant.name }}'
        template_blocks: []
    merchant relation request status change:
        audience: customer
        entity_names:
            - Customer
            - MerchantRelationRequest
        html_template: merchantRelationRequest/mail/merchant_relation_request_status_change.html.twig
        text_template: merchantRelationRequest/mail/merchant_relation_request_status_change.text.twig
        subject_glossary_key: merchant_relation_request.mail.merchant_relation_request_status_change.subject
        recipients:
            - email: '{{ mail.customer.email }}'
              name: '{{ mail.customer.firstName }} {{ mail.customer.lastName }}'
        template_blocks: []
    merchant relationship delete:
        audience: customer
        entity_names:
            - CompanyBusinessUnit
            - Merchant
        html_template: merchantRelationship/mail/merchant_relationship_delete.html.twig
        text_template: merchantRelationship/mail/merchant_relationship_delete.text.twig
        subject_glossary_key: merchant_relationship.mail.trans.merchant_relationship_delete.subject
        recipients:
            - email: '{{ mail.companyBusinessUnit.email }}'
        template_blocks: []
    merchant restore password:
        audience: merchant_user
        entity_names:
            - Merchant
            - User
        html_template: merchantUserPasswordResetMail/mail/merchant_restore_password.html.twig
        text_template: merchantUserPasswordResetMail/mail/merchant_restore_password.text.twig
        subject_glossary_key: mail.merchant.restore_password.subject
        recipients:
            - email: '{{ mail.user.username }}'
              name: '{{ mail.user.firstName }} {{ mail.user.lastName }}'
        template_blocks: []
    newsletter subscribed mail:
        audience: customer
        entity_names:
            - NewsletterSubscriber
        html_template: newsletter/mail/subscribed.html.twig
        text_template: newsletter/mail/subscribed.text.twig
        subject_glossary_key: mail.newsletter.subscribed.subject
        recipients:
            - email: '{{ mail.newsletterSubscriber.email }}'
        template_blocks: []
    newsletter unsubscribed mail:
        audience: customer
        entity_names:
            - NewsletterSubscriber
        html_template: newsletter/mail/unsubscribed.html.twig
        text_template: newsletter/mail/unsubscribed.text.twig
        subject_glossary_key: mail.newsletter.unsubscribed.subject
        recipients:
            - email: '{{ mail.newsletterSubscriber.email }}'
        template_blocks: []
    notify order amendment applied:
        audience: customer
        entity_names:
            - Order
            - Quote
        html_template: sales-order-amendment-oms/Mail/notify-order-amendment-applied.html.twig
        text_template: sales-order-amendment-oms/Mail/notify-order-amendment-applied.text.twig
        subject_glossary_key: sales_order_amendment_oms.mail.order_amendment_applied.subject
        recipients:
            - email: '{{ mail.quote.customer.email }}'
        template_blocks:
            - order_details
    notify order amendment failed:
        audience: customer
        entity_names:
            - Order
            - Quote
        html_template: sales-order-amendment-oms/Mail/notify-order-amendment-failed.html.twig
        text_template: sales-order-amendment-oms/Mail/notify-order-amendment-failed.text.twig
        subject_glossary_key: sales_order_amendment_oms.mail.order_amendment_failed.subject
        recipients:
            - email: '{{ mail.quote.customer.email }}'
        template_blocks:
            - order_details
    order confirmation mail:
        audience: customer
        entity_names:
            - Order
        html_template: oms/mail/order_confirmation.html.twig
        text_template: oms/mail/order_confirmation.text.twig
        subject_glossary_key: mail.order.confirmation.subject
        recipients:
            - email: '{{ mail.order.email }}'
              name: '{{ mail.order.firstName }} {{ mail.order.lastName }}'
        template_blocks:
            - order_details
    order shipped mail:
        audience: customer
        entity_names:
            - Order
        html_template: oms/mail/order_shipped.html.twig
        text_template: oms/mail/order_shipped.text.twig
        subject_glossary_key: mail.order.shipped.subject
        recipients:
            - email: '{{ mail.order.email }}'
              name: '{{ mail.order.firstName }} {{ mail.order.lastName }}'
        subject_translation_parameters:
            '%orderReference%': '{{ mail.order.orderReference }}'
        template_blocks: []
    recurring_orders.notify_buyer_placement_failure:
        audience: customer
        entity_names:
            - Customer
            - RecurringSchedule
        html_template: OrderExperienceManagement/Mail/notify-buyer-placement-failure.html.twig
        text_template: OrderExperienceManagement/Mail/notify-buyer-placement-failure.text.twig
        subject_glossary_key: recurring_orders.mail.notify_buyer_placement_failure.subject
        subject_translation_parameters:
            '%schedule_name%': '{{ mail.recurringSchedule.name }}'
        template_blocks: []
    recurring_orders.notify_buyer_upcoming_order:
        audience: customer
        entity_names:
            - Customer
            - RecurringSchedule
        html_template: OrderExperienceManagement/Mail/notify-buyer-upcoming-order.html.twig
        text_template: OrderExperienceManagement/Mail/notify-buyer-upcoming-order.text.twig
        subject_glossary_key: recurring_orders.mail.notify_buyer_upcoming_order.subject
        subject_translation_parameters:
            '%schedule_name%': '{{ mail.recurringSchedule.name }}'
            '%execution_date%': '{{ mail.recurringSchedule.nextTriggerDate }}'
        template_blocks: []
    recurring_orders.notify_buyer_validation_failed:
        audience: customer
        entity_names:
            - Customer
            - RecurringSchedule
        html_template: OrderExperienceManagement/Mail/notify-buyer-validation-failed.html.twig
        text_template: OrderExperienceManagement/Mail/notify-buyer-validation-failed.text.twig
        subject_glossary_key: recurring_orders.mail.notify_buyer_validation_failed.subject
        subject_translation_parameters:
            '%schedule_name%': '{{ mail.recurringSchedule.name }}'
            '%execution_date%': '{{ mail.recurringSchedule.nextTriggerDate }}'
        template_blocks: []
    user password restore:
        audience: back_office_user
        entity_names:
            - User
        html_template: userPasswordResetMail/mail/restore_password.html.twig
        text_template: userPasswordResetMail/mail/restore_password.text.twig
        subject_glossary_key: mail.auth.restore_password.subject
        recipients:
            - email: '{{ mail.user.username }}'
        template_blocks: []
{% endraw %}
```

</details>

The file does not declare the order invoice and the two Self-Service Portal inquiry emails. Their builder plugins set values that a declaration cannot express: the invoice BCC address from `SalesInvoiceConfig::getOrderInvoiceBcc()` and the inquiry URL from `SelfServicePortalConfig`. These mail types keep their builder plugins.

Populate the catalog:

```bash
console mail-management:scan
```

The command is idempotent. Run it again after every change to a declaration file. It accepts the following options:

- `--dry-run` reports what the scan would write without writing anything.
- `--mail-type=<name>` restricts the scan to the named mail type. Repeat the option to scan several mail types.

The scan fails without writing anything when a declaration is invalid. Invalid declarations include malformed YAML, a missing or unsupported `audience`, an unknown field, a field of the wrong type, and an address without an `email`. A module file that changes a field another module declares, and a template block key that equals the type of a registered block plugin, are invalid too. It warns about a stored mail type that is no longer declared. The scan never deletes a mail type, so such a row and its versions stay until you remove them.

The catalog table must exist before the scan runs. Add the scan to every install recipe in `config/install/` right after the database step, which is `init-database` in the development and Docker recipes and `propel-migrate` in the production recipes. For example:

**config/install/docker.yml**

```yaml
sections:
    init-storages-per-region:
        init-database:
            command: 'vendor/bin/console setup:init-db'

        scan-mail-templates:
            command: 'vendor/bin/console mail-management:scan'
```

{% info_block warningBox "Verification" %}

1. Make sure the `mail-management:scan` output ends with a summary line in the format `Scanned <N> definitions: <N> created, <N> updated.` and reports no errors.
2. Make sure the `spy_mail_type` table contains one row per declared mail type and every row has `is_system` set to `1`.
3. On the Storefront, request a password reset for a customer account. Make sure the email of the `customer restore password` mail type arrives with the content of its Default Template. This proves that `MailTemplateMailSendStrategyPlugin` sends the mail.

{% endinfo_block %}

### 6) Set up the configuration

A layout is the branded header and footer around an email body. The core module declares no layout and wraps nothing by default, because the chrome is your project's branding. Declare your layouts so that authors write the body only and choose the layout per email in the Back Office.

| CONFIGURATION | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| MailManagementConfig::getLayouts() | Returns the layouts a mail type can be wrapped in, keyed by layout name. Each layout has a Back Office label and one Twig template per template part. A layout template renders the body into its `content` block. | Pyz\Zed\MailManagement |
| MailManagementConfig::getDefaultLayoutName() | Returns the layout of a mail type that names none. The core default is `none`, which renders the body alone. | Pyz\Zed\MailManagement |
| MailManagementConfig::getCmsBlockTemplateToLayoutMap() | Maps the wrapper template of a CMS block to a layout. The visual builder reads it when it starts a design from a mail template that renders a CMS block. A wrapper that is not mapped gives the design no layout, and the builder shows a warning. | Pyz\Zed\MailManagement |

The following example declares one layout from the email CMS block templates of the Spryker demo shops, which already render their body into a `content` block. Replace the template names with your own layout templates.

**src/Pyz/Zed/MailManagement/MailManagementConfig.php**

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

    /**
     * @return array<string, string>
     */
    public function getCmsBlockTemplateToLayoutMap(): array
    {
        return [
            '@CmsBlock/template/email-template-with-header-and-footer.html.twig' => static::LAYOUT_NAME_HEADER_AND_FOOTER,
            '@CmsBlock/template/email-template-with-header-and-footer.text.twig' => static::LAYOUT_NAME_HEADER_AND_FOOTER,
            '@CmsBlock/template/email-template-empty.twig' => SharedMailManagementConfig::LAYOUT_NAME_NONE,
        ];
    }
}
```

The other `MailManagementConfig` methods, such as the source size limit, the maximum number of blocks in a design, and the default email style of the visual builder, have working defaults. They are described in [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html) and [Extend the visual email builder](/docs/pbc/all/emails/latest/extend-the-visual-email-builder.html).

{% info_block warningBox "Verification" %}

After you complete [step 7](#7-set-up-the-back-office-navigation), open any email in **Emails > Automated emails**. Make sure the **Layout** field in the email settings offers **Header and footer**.

{% endinfo_block %}

### 7) Set up the Back Office navigation

The module ships its own `navigation.xml`, but if your project sets `ZedNavigationConfig::getMergeStrategy()` to `ZedNavigationConfig::BREADCRUMB_MERGE_STRATEGY`, the Back Office builds the menu from `config/Zed/navigation.xml` only. A module page that the project file does not declare is then dropped without an error. Add an **Emails** section with both pages to the `<config>` element of the project file. The `bundle`, `controller`, and `action` values must match the module file, because the merge pairs the entries by page key and bundle. The hidden pages of the module, such as the visual builder page, are merged in from the module file and need no entry.

**config/Zed/navigation.xml**

```xml
<emails>
    <label>Emails</label>
    <title>Emails</title>
    <icon>mail</icon>
    <uri>#</uri>
    <pages>
        <mail-templates>
            <label>Automated emails</label>
            <title>Automated emails</title>
            <bundle>mail-management</bundle>
            <controller>index</controller>
            <action>index</action>
        </mail-templates>
        <mail-recipient-groups>
            <label>Recipient groups</label>
            <title>Recipient groups</title>
            <bundle>mail-management</bundle>
            <controller>mail-recipient-group</controller>
            <action>index</action>
        </mail-recipient-groups>
    </pages>
</emails>
```

Rebuild the navigation cache and warm up the Back Office router cache, so that a running environment resolves the new routes:

```bash
console navigation:build-cache
console router:cache:warm-up:backoffice
```

{% info_block warningBox "Verification" %}

Log in to the Back Office as a user of a role with access to every module. Make sure the navigation menu shows **Emails** with the **Automated emails** and **Recipient groups** pages, and that **Automated emails** lists the mail types from [step 5](#5-declare-the-mail-types-and-populate-the-catalog).

{% endinfo_block %}

### 8) Grant access to Back Office roles

The feature controllers check no permission of their own. The Zed route ACL protects them, so a role reaches only the `mail-management` actions that its rules allow. A role with access to every module, such as the root role that the default installer creates, needs no changes.

Grant the actions that change state, compile Twig, or send mail only to roles that may author email content. A role with these actions can change what customers receive, run Twig through the compiler, and send mail to an address of the user's choice.

| ACCESS | BUNDLE | CONTROLLER | ACTIONS |
| --- | --- | --- | --- |
| Read | mail-management | index | index, table |
| Read | mail-management | manage | index, create |
| Read | mail-management | editor | index |
| Read | mail-management | builder | index |
| Read | mail-management | preview | index, suggest |
| Read | mail-management | mail-recipient-group | index, table |
| Change email settings and versions | mail-management | manage | settings, delete, status, toggle-sending |
| Save a version in the code editor | mail-management | editor | save |
| Save a design in the visual builder | mail-management | builder | save |
| Compile and render authored Twig for the preview | mail-management | preview | render |
| Send a test email | mail-management | test-send | send |
| Change recipient groups | mail-management | mail-recipient-group | edit, delete |

The visual builder saves through `builder/save` and previews through `preview/render`, so a role that designs emails needs both. To add rules to a role, see [Edit user roles](/docs/pbc/all/user-management/latest/base-shop/manage-in-the-back-office/manage-user-roles/edit-user-roles.html). For the Twig sandbox that authored content renders in, see [Extend Email Template Management](/docs/pbc/all/emails/latest/extend-email-template-management.html).

{% info_block warningBox "Verification" %}

Log in as a user of a role that has only the read actions. Make sure the user can open **Emails > Automated emails** and an email page, and that the Back Office denies access when the user saves a version.

{% endinfo_block %}

### 9) Build the Back Office assets

The code editor registers its **Insert variable** menu for the Gui rich-text editor, and the visual builder is a separate TypeScript entry point with its own styles. The Back Office frontend builder picks up the entry points in `assets/Zed/js/` of every installed module, so rebuilding the Back Office assets is enough:

```bash
console frontend:zed:build
```

{% info_block warningBox "Verification" %}

1. Make sure `js/spryker-zed-mail-management-builder.js` and `css/spryker-zed-mail-management-builder.css` exist in `public/Backoffice/assets/`.
2. In the Back Office, go to **Emails > Automated emails** and open the email of the `customer restore password` mail type.
3. Click **Create version**, create a version for a store and a language, and open it with **Edit > Builder**. Make sure the **Blocks** tab lists the eight blocks from [step 4](#4-set-up-behavior) in the order of the plugin stack.
4. Add a **Heading** block, save the design, and publish the version.
5. On the Storefront of that store and language, request a password reset. Make sure the email contains the heading of your design.
6. Delete the version and request a password reset again. Make sure the email contains its Default Template again.

{% endinfo_block %}

### 10) Optional: Set the preview defaults

When an author previews or test-sends an email that applies to all stores or all languages, the preview needs a concrete store and language to render for. The module ships a configuration schema for the [Configuration Management feature](/docs/dg/dev/integrate-and-configure/integrate-configuration-feature.html), `vendor/spryker/mail-management/resources/configuration/mail_management.configuration.yml`, with three settings:

| SETTING | CONFIGURATION KEY | APPLIES TO | OPTIONS |
| --- | --- | --- | --- |
| Default preview store (customer emails) | `mail_management:preview:defaults:store_name` | Customer emails | Every store |
| Default preview language (customer emails) | `mail_management:preview:defaults:customer_locale_name` | Customer emails | Every store locale |
| Default preview language (Back Office and merchant user emails) | `mail_management:preview:defaults:user_locale_name` | Back Office and merchant user emails | Every Back Office locale |

While a setting has no value, the preview uses the first store, the first locale of that store, and the first Back Office locale. The module does not depend on the `Configuration` module, so without it the preview always uses these fallbacks.

If your project has the Configuration Management feature, synchronize the schema:

```bash
console configuration:sync
```

{% info_block warningBox "Verification" %}

In the Back Office, go to **Configuration**. Make sure the **Email Templates** feature shows the **Preview defaults** group on its **Preview** tab with the three settings.

{% endinfo_block %}
