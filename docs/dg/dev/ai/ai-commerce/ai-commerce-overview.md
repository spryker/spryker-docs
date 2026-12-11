---
title: AI Commerce overview
description: Technical overview of the AI Commerce SprykerFeature package — architecture, AiFoundation integration, and available features.
last_updated: Dec 8, 2026
template: concept-topic-template
---

AI Commerce is a `SprykerFeature` package (`spryker-feature/ai-commerce`) that provides AI-powered storefront capabilities. All features in this package are built on top of the `AiFoundation` abstraction layer, which decouples business logic from the underlying AI provider.

## Package structure

The `spryker-feature/ai-commerce` package follows the standard Spryker module structure and ships modules across the Zed, Yves, Client, and Shared layers. Each AI feature within the package is self-contained — it registers its own plugins, configuration, and translations.

## AiFoundation integration

Every AI feature in the package communicates with an AI provider exclusively through `AiFoundation`. This means:

- **Provider-agnostic** — the AI provider (for example, OpenAI) is configured outside the feature code. Switching providers requires only a configuration change.
- **Named configurations** — each feature can use a dedicated named configuration entry in `AiFoundation`. This isolates provider settings per feature and keeps audit log entries separate, making it easy to review or debug AI interactions for a specific feature.
- **Audit logging** — all AI calls made through `AiFoundation` are recorded in the audit log. Using a named configuration per feature lets you filter the log by feature.

For the base `AiFoundation` setup, see [Install AI Commerce](/docs/dg/dev/ai/ai-commerce/install-ai-commerce.html#2-configure-aifoundation).

## Available features

<div class="width-100">

| FEATURE | DESCRIPTION |
|---------|-------------|
| [Visual Add to Cart](/docs/dg/dev/ai/ai-commerce/visual-add-to-cart/visual-add-to-cart.html) | Lets buyers upload a product image or a PDF order form on the Quick Order page. AI recognizes the products and quantities in the file and pre-fills the quick order form with matching SKUs. |
| [Back Office Assistant](/docs/dg/dev/ai/ai-commerce/backoffice-assistant/backoffice-assistant.html) | An AI-powered chat widget embedded in the Back Office. Admin users can ask natural language questions, navigate the Back Office, diagnose order issues, and create or update discounts. |
| [Storefront Assistant](/docs/dg/dev/ai/ai-commerce/storefront-assistant/storefront-assistant.html) | An AI shopping chat on the Storefront for logged-in customers. Agents search the catalog with Client-layer tools and stream the answer, product cards, and comparisons to the browser. |
| [Agentic Commerce](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html) | Lets an AI assistant act for a buyer in the shop with the buyer's consent. The assistant reads prices, fills carts through MCP tools, and gives the buyer a link that opens the cart in the shop. |
| [Smart PIM](/docs/dg/dev/ai/ai-commerce/smart-pim/smart-pim.html) | An AI assistant embedded in the Back Office product creation and editing pages. Helps catalog managers fill in product attributes, descriptions, and metadata through a conversational interface. |
| [Smart CMS Content Assistant](/docs/dg/dev/ai/ai-commerce/content-assistant/smart-cms-content-assistant.html) | An AI-powered panel in the Back Office CMS Page and CMS Block glossary editors. Lets Back Office users generate and refine placeholder content per locale through a conversational AI interface. |

</div>

## Installation

To install the AI Commerce base package, see [Install AI Commerce](/docs/dg/dev/ai/ai-commerce/install-ai-commerce.html). Individual features require additional installation steps — see their respective installation guides linked in the table above.

## Customization

To let a feature or agent work with data that no built-in tool covers, add a project-level tool and toolset. For instructions and the security rules that apply, see [Extend AI Commerce agents with custom toolsets](/docs/dg/dev/ai/ai-commerce/extend-ai-commerce-agents-with-toolsets.html).
