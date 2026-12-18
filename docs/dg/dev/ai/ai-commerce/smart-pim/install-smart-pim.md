---
title: Install Smart PIM
description: Learn how to install the Smart PIM feature that provides AI-powered content improvement, image alt text generation, category suggestions, and translation on Back Office product pages.
last_updated: Dec 14, 2026
template: feature-integration-guide-template
---

Smart PIM is an AI tool embedded in the Back Office product creation and editing pages. It provides AI-powered capabilities for improving product content, generating image alt text, suggesting categories, and translating product data. This document describes how to install the Smart PIM feature.

## Install the feature core

Follow the steps in the following sections to install the Smart PIM feature core.

### Prerequisites

Install the required features:

| NAME | VERSION | INSTALLATION GUIDE |
|------|---------|-------------------|
| AI Commerce | {{page.release_tag}} | [Install AI Commerce](/docs/dg/dev/ai/ai-commerce/install-ai-commerce.html) |
| Product Management | {{page.release_tag}} | |

Make sure the following modules are installed at the required minimum versions:

| MODULE | MINIMUM VERSION |
|--------|----------------|
| `spryker/ai-commerce` | `^0.4.2` |
| `spryker/product-category` | `^4.33.1` |
| `spryker/product-management` | `^0.20.9` |
| `spryker/product-management-extension` | `^1.11.0` |
| `spryker-shop/quick-order-page-extension` | `^1.3.0` |

### 1) Generate transfers and run database migration

```bash
console transfer:generate
console propel:install
```

### 2) Add configuration constants

Add the project-level constants interface to define the Smart PIM configuration name and the Back Office setting keys:

**src/Pyz/Shared/AiCommerce/AiCommerceConstants.php**

```php
<?php

declare(strict_types = 1);

namespace Pyz\Shared\AiCommerce;

use SprykerFeature\Shared\AiCommerce\AiCommerceConstants as SprykerFeatureAiCommerceConstants;

interface AiCommerceConstants extends SprykerFeatureAiCommerceConstants
{
    public const string CONFIGURATION_KEY_OPENAI_API_TOKEN = 'ai_vendor:openai:general:api_token';
    public const string CONFIGURATION_KEY_SMART_PIM_AI_CONFIGURATION = 'ai_commerce:smart_pim:ai_vendor:ai_configuration';
    public const string CONFIGURATION_KEY_SMART_PIM_OPENAI_MODEL = 'ai_commerce:smart_pim:ai_vendor:openai_model';

    public const string AI_CONFIGURATION_SMART_PIM_OPENAI = 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_OPENAI';
}
```

### 3) Configure AI models for Smart PIM

Add the Smart PIM named AI configuration entry to `config/Shared/config_ai.php`. The API token and model are resolved at runtime from the Back Office Configuration UI using the `CONFIGURATION_REFERENCE_PREFIX`:

`config/Shared/config_ai.php`

```php
<?php

use Pyz\Shared\AiCommerce\AiCommerceConstants;
use Spryker\Shared\AiFoundation\AiFoundationConstants;

$config[AiFoundationConstants::AI_CONFIGURATIONS][AiCommerceConstants::AI_CONFIGURATION_SMART_PIM_OPENAI] = [
    'provider_name' => AiFoundationConstants::PROVIDER_OPENAI_RESPONSES,
    'provider_config' => [
        'key' => AiFoundationConstants::CONFIGURATION_REFERENCE_PREFIX . AiCommerceConstants::CONFIGURATION_KEY_OPENAI_API_TOKEN,
        'model' => AiFoundationConstants::CONFIGURATION_REFERENCE_PREFIX . AiCommerceConstants::CONFIGURATION_KEY_SMART_PIM_OPENAI_MODEL,
        'parameters' => [
            'reasoning' => [
                'effort' => 'none',
            ],
        ],
    ],
];
```

{% info_block infoBox "Multiple AI providers" %}

The example above registers an OpenAI configuration. To offer AWS Bedrock and Anthropic as selectable providers for Smart PIM, see [Configure multiple AI providers](/docs/dg/dev/ai/ai-commerce/configure-multiple-ai-providers.html).

{% endinfo_block %}

### 4) Configure Smart PIM

Override `AiCommerceConfig` in the Zed layer to route all Smart PIM capabilities to the Smart PIM named configuration. Each capability reads the vendor selected in the Back Office and returns the matching configuration name, defaulting to the OpenAI configuration:

**src/Pyz/Zed/AiCommerce/AiCommerceConfig.php**

```php
<?php

declare(strict_types = 1);

namespace Pyz\Zed\AiCommerce;

use Pyz\Shared\AiCommerce\AiCommerceConstants;
use SprykerFeature\Zed\AiCommerce\AiCommerceConfig as SprykerFeatureAiCommerceConfig;

class AiCommerceConfig extends SprykerFeatureAiCommerceConfig
{
    public function getContentImproverAiConfigurationName(): ?string
    {
        return $this->getSmartPimAiConfigurationName();
    }

    public function getImageAltTextAiConfigurationName(): ?string
    {
        return $this->getSmartPimAiConfigurationName();
    }

    public function getCategorySuggestionAiConfigurationName(): ?string
    {
        return $this->getSmartPimAiConfigurationName();
    }

    public function getTranslationAiConfigurationName(): ?string
    {
        return $this->getSmartPimAiConfigurationName();
    }

    protected function getSmartPimAiConfigurationName(): ?string
    {
        return $this->getModuleConfig(
            AiCommerceConstants::CONFIGURATION_KEY_SMART_PIM_AI_CONFIGURATION,
            AiCommerceConstants::AI_CONFIGURATION_SMART_PIM_OPENAI,
        );
    }
}
```

### 5) Set up behavior

Register the following plugins to wire Smart PIM into the product management form.

Register the category lifecycle plugins in `ProductDependencyProvider`:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
|--------|---------------|---------------|-----------|
| `ProductCategoryProductAbstractPostCreatePlugin` | Saves category assignments when an abstract product is created. Required for Smart PIM category suggestions to be persisted. | | `Spryker\Zed\ProductCategory\Communication\Plugin\Product` |
| `ProductCategoryProductAbstractAfterUpdatePlugin` | Updates category assignments when an abstract product is updated. Required for Smart PIM category suggestions to be persisted. | | `Spryker\Zed\ProductCategory\Communication\Plugin\Product` |

**src/Pyz/Zed/Product/ProductDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Product;

use Spryker\Zed\Kernel\Container;
use Spryker\Zed\Product\ProductDependencyProvider as SprykerProductDependencyProvider;
use Spryker\Zed\ProductCategory\Communication\Plugin\Product\ProductCategoryProductAbstractAfterUpdatePlugin;
use Spryker\Zed\ProductCategory\Communication\Plugin\Product\ProductCategoryProductAbstractPostCreatePlugin;

class ProductDependencyProvider extends SprykerProductDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\ProductExtension\Dependency\Plugin\ProductAbstractPostCreatePluginInterface>
     */
    protected function getProductAbstractPostCreatePlugins(): array
    {
        return [
            // ... other plugins
            new ProductCategoryProductAbstractPostCreatePlugin(),
        ];
    }

    /**
     * @param \Spryker\Zed\Kernel\Container $container
     *
     * @return array<\Spryker\Zed\ProductExtension\Dependency\Plugin\ProductAbstractAfterUpdatePluginInterface>
     */
    protected function getProductAbstractAfterUpdatePlugins(Container $container): array
    {
        return [
            // ... other plugins
            new ProductCategoryProductAbstractAfterUpdatePlugin(),
        ];
    }
}
```

Register the product form plugins in `ProductManagementDependencyProvider`:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
|--------|---------------|---------------|-----------|
| `ProductCategoryAbstractFormExpanderPlugin` | Adds the category field to the abstract product form, enabling Smart PIM to populate and display category suggestions. | | `Spryker\Zed\ProductCategory\Communication\Plugin\ProductManagement` |
| `ProductManagementAiProductAbstractFormTabContentProviderWithPriorityPlugin` | Adds the Smart PIM AI panel as a tab content provider in the abstract product form. | | `SprykerFeature\Zed\AiCommerce\Communication\Plugin\ProductManagement` |

**src/Pyz/Zed/ProductManagement/ProductManagementDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductManagement;

use Spryker\Zed\ProductManagement\ProductManagementDependencyProvider as SprykerProductManagementDependencyProvider;
use Spryker\Zed\ProductCategory\Communication\Plugin\ProductManagement\ProductCategoryAbstractFormExpanderPlugin;
use SprykerFeature\Zed\AiCommerce\Communication\Plugin\ProductManagement\ProductManagementAiProductAbstractFormTabContentProviderWithPriorityPlugin;

class ProductManagementDependencyProvider extends SprykerProductManagementDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\ProductManagementExtension\Dependency\Plugin\ProductAbstractFormExpanderPluginInterface>
     */
    protected function getProductAbstractFormExpanderPlugins(): array
    {
        return [
            // ... other plugins
            new ProductCategoryAbstractFormExpanderPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\ProductManagementExtension\Dependency\Plugin\ProductAbstractFormTabContentProviderWithPriorityPluginInterface>
     */
    protected function getProductAbstractFormTabContentProviderWithPriorityPlugins(): array
    {
        return [
            // ... other plugins
            new ProductManagementAiProductAbstractFormTabContentProviderWithPriorityPlugin(),
        ];
    }
}
```

Register the Twig plugin to make Smart PIM Twig utilities available in the Back Office:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
|--------|---------------|---------------|-----------|
| `AiCommerceTwigPlugin` | Registers Twig functions and variables required by Smart PIM modals on product pages. | | `SprykerFeature\Zed\AiCommerce\Communication\Plugin\Twig` |

**src/Pyz/Zed/Twig/TwigDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Twig;

use Spryker\Zed\Twig\TwigDependencyProvider as SprykerTwigDependencyProvider;
use SprykerFeature\Zed\AiCommerce\Communication\Plugin\Twig\AiCommerceTwigPlugin;

class TwigDependencyProvider extends SprykerTwigDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\TwigExtension\Dependency\Plugin\TwigPluginInterface>
     */
    protected function getTwigPlugins(): array
    {
        return [
            // ... other plugins
            new AiCommerceTwigPlugin(),
        ];
    }
}
```

### 6) Extend product management templates

Override the following product management Twig templates to include the Smart PIM AI modals partial. Each template extends its core counterpart and includes the partial in the `content` block:

**src/Pyz/Zed/ProductManagement/Presentation/Add/index.twig**

```twig
{% raw %}
{% extends '@Spryker:ProductManagement/Add/index.twig' %}
{% block content %}
    {{ parent() }}
    {% include '@SprykerFeature:AiCommerce/SmartProductManagement/_partials/product-management-ai-modals.twig' ignore missing %}
{% endblock %}
{% endraw %}
```

**src/Pyz/Zed/ProductManagement/Presentation/AddVariant/index.twig**

```twig
{% raw %}
{% extends '@Spryker:ProductManagement/AddVariant/index.twig' %}
{% block content %}
    {{ parent() }}
    {% include '@SprykerFeature:AiCommerce/SmartProductManagement/_partials/product-management-ai-modals.twig' ignore missing %}
{% endblock %}
{% endraw %}
```

**src/Pyz/Zed/ProductManagement/Presentation/Edit/index.twig**

```twig
{% raw %}
{% extends '@Spryker:ProductManagement/Edit/index.twig' %}
{% block content %}
    {{ parent() }}
    {% include '@SprykerFeature:AiCommerce/SmartProductManagement/_partials/product-management-ai-modals.twig' ignore missing %}
{% endblock %}
{% endraw %}
```

**src/Pyz/Zed/ProductManagement/Presentation/Edit/variant.twig**

```twig
{% raw %}
{% extends '@Spryker:ProductManagement/Edit/variant.twig' %}
{% block content %}
    {{ parent() }}
    {% include '@SprykerFeature:AiCommerce/SmartProductManagement/_partials/product-management-ai-modals.twig' ignore missing %}
{% endblock %}
{% endraw %}
```

{% info_block warningBox "Verification" %}

In the Back Office, open a product create or edit page. Make sure the Smart PIM AI panel is visible in the product form.

{% endinfo_block %}

### 7) Sync configuration and build frontend assets

Define the AI configuration and model settings for Smart PIM in `data/configuration/ai_commerce.configuration.yml`. These settings back the `configuration::` references registered in `config/Shared/config_ai.php`, so they must exist before syncing:

**data/configuration/ai_commerce.configuration.yml**

```yaml
features:
    - key: ai_commerce
      tabs:
          - key: smart_pim
            name: Smart PIM
            description: Smart PIM AI configuration shared across category suggestion, translation, image alt text, and content improver features.
            enabled: true
            order: 3
            groups:
                - key: ai_vendor
                  name: AI Vendor
                  description: AI configuration and vendor model used for all Smart PIM features (category suggestion, translation, image alt text, content improver). Only the model field matching the selected AI Configuration is shown.
                  enabled: true
                  order: 1
                  scopes:
                      - global
                  settings:
                      - key: ai_configuration
                        name: AI Configuration
                        description: AI configuration used for all Smart PIM features (category suggestion, translation, image alt text, content improver).
                        type: radio
                        default_value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_OPENAI'
                        enabled: true
                        secret: false
                        storefront: false
                        order: 1
                        scopes:
                            - global
                        options:
                            - value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_OPENAI'
                              label: OpenAI
                            - value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_AWS'
                              label: AWS Bedrock
                            - value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_ANTHROPIC'
                              label: Anthropic
                      - key: openai_model
                        name: OpenAI Model
                        description: The OpenAI model used for the Smart PIM AI configuration. Model must support image input and structured output.
                        type: select
                        default_value: 'gpt-6-luna'
                        enabled: true
                        secret: false
                        storefront: false
                        order: 2
                        scopes:
                            - global
                        options:
                            - value: 'gpt-6-luna'
                              label: GPT-6 Luna
                            - value: 'gpt-6.1-terra'
                              label: GPT-6.1 Terra
                        dependencies:
                            - when:
                                  any:
                                      - setting: ai_commerce:smart_pim:ai_vendor:ai_configuration
                                        operator: equals
                                        value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_OPENAI'
                      - key: aws_model
                        name: AWS Bedrock Model
                        description: The AWS Bedrock model identifier used for the Smart PIM AI configuration. Model must support image input and structured output.
                        type: select
                        default_value: 'eu.anthropic.claude-haiku-5-5'
                        enabled: true
                        secret: false
                        storefront: false
                        order: 3
                        scopes:
                            - global
                        options:
                            - value: 'eu.anthropic.claude-haiku-5-5'
                              label: Claude Haiku 5.5
                            - value: 'eu.anthropic.claude-sonnet-5-5'
                              label: Claude Sonnet 5.5
                        dependencies:
                            - when:
                                  any:
                                      - setting: ai_commerce:smart_pim:ai_vendor:ai_configuration
                                        operator: equals
                                        value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_AWS'
                      - key: anthropic_model
                        name: Anthropic Model
                        description: The Anthropic model used for the Smart PIM AI configuration. Model must support image input and structured output.
                        type: select
                        default_value: 'claude-haiku-5-5'
                        enabled: true
                        secret: false
                        storefront: false
                        order: 4
                        scopes:
                            - global
                        options:
                            - value: 'claude-haiku-5-5'
                              label: Claude Haiku 5.5
                            - value: 'claude-sonnet-5-5'
                              label: Claude Sonnet 5.5
                        dependencies:
                            - when:
                                  any:
                                      - setting: ai_commerce:smart_pim:ai_vendor:ai_configuration
                                        operator: equals
                                        value: 'AI_COMMERCE:AI_CONFIGURATION_SMART_PIM_ANTHROPIC'
```

Sync the AI Commerce configuration to the database and build frontend assets:

```bash
console configuration:sync
console frontend:project:install-dependencies
console frontend:zed:build
console twig:cache:warmer
```

### 8) Configure the AI provider and model

Smart PIM sends its requests to the AI provider and model that you select in the Back Office. To configure them, do the following:

1. Set the API credentials of the AI provider as described in [Set credentials in the Back Office](/docs/dg/dev/ai/ai-commerce/configure-multiple-ai-providers.html#3-set-credentials-in-the-back-office).
2. In **AI Commerce&nbsp;<span aria-label="and then">></span>&nbsp;Smart PIM&nbsp;<span aria-label="and then">></span>&nbsp;AI Vendor**, select the provider and the model as described in [Select the active provider per feature](/docs/dg/dev/ai/ai-commerce/configure-multiple-ai-providers.html#4-select-the-active-provider-per-feature).

{% info_block warningBox "Verification" %}

In the Back Office, open a product create or edit page and use a Smart PIM capability such as content improvement or category suggestion. Make sure the AI returns a valid response.

{% endinfo_block %}
