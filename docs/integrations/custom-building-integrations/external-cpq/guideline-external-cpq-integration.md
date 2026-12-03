---
title: Integrating an external CPQ with Spryker
description: Plan a CPQ integration with Spryker - choose the embedded or headless pattern, decide who owns configuration rules, price, stock and quotes, and learn the rules that always hold.
last_updated: Dec 3, 2026
template: concept-topic-template
---

## At a glance

- **Who owns what:** the CPQ owns configuration rules, price and, when it offers it, stock. Spryker owns cart, checkout, order placement and the order handoff.
- **Decision 1, how the buyer configures:** embedded configurator (default) reuses the CPQ's UI and needs an adapter; headless means your team builds the full configuration UI.
- **Decision 2, where quotes are negotiated:** Spryker request for quote (default), or the CPQ's own quote process when sales works there.
- **What you build:** see [What the project builds](#what-the-project-builds).
- **Risks to plan for:** CPQ outage at checkout, overselling until the CPQ or ERP reserves stock, CPQ licence cost per API call, and double discounts on contract prices.
- **Flexibility:** several configurators can run side by side, and orders keep their configuration, so order history and returns work without the CPQ.
- **Applies from** Spryker release 202604.0.

## Scope

A configurable product is sold in Spryker as one concrete product, but the buyer orders a combination of options that
only the configurator can validate and price, and often only the CPQ knows its stock.
Spryker's Configurable Product feature carries a configuration from the configurator through cart, wishlist, shopping
list, request for quote, order and reorder. The
[feature overview](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html)
and the
[configuration process flow](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html)
describe the configured item, the configurator gateway and the journey. This guideline covers what an external CPQ
adds: the pattern, ownership of data, price and stock, and a safe connection.

This guideline covers the connection between Spryker and the CPQ. The ERP and the CRM appear only where the CPQ reads
from them or hands data over to them; their integration with Spryker is out of scope.

To keep the project upgradable, build the integration according
to the [project development guidelines](/docs/dg/dev/guidelines/project-development-guidelines.html) and
[Keeping a project upgradable](/docs/dg/dev/guidelines/keeping-a-project-upgradable/keeping-a-project-upgradable.html).

## Rules that always hold

These rules hold in every pattern. The pattern, the quote owner, price caching and how Spryker discounts apply are
negotiable per project. Capability names such as On-demand validation and Configuration stock are defined in
[What to establish about the CPQ](#what-to-establish-about-the-cpq).

<div class="width-100">

| Rule | Why |
|---|---|
| Configuration rules run only in the CPQ. | The CPQ is the single source of the product model; a second rule engine drifts with every model change. |
| Spryker owns cart, checkout, order placement, reorder and the order handoff, and calls the CPQ when it needs data. | Tax, payment, approval and order management run in Spryker; the order is placed where they run. |
| The CPQ sets the price of a configured line; a negotiated price overrides it. | One price authority per step. The CPQ price is the start price for negotiation. |
| The CPQ sets the stock of a configured line when the CPQ offers Configuration stock; otherwise Spryker availability of the concrete product applies. | One stock authority per line. The stock of a configuration depends on its options, which only the CPQ, or the ERP behind it, knows. |
| The order keeps the configuration: configurator key, configuration and display data. | Order history, Back Office, returns and the ERP handoff work without calling the CPQ. |
| Spryker never takes a price, stock or completeness posted by a browser or API client as given: the configurator gateway checks the signed result, and an API client's post is confirmed with the CPQ through On-demand validation, or Zed replaces the posted price and stock with values from a source Spryker trusts: a CPQ call or the catalog. | Glue accepts the configuration as posted; the CPQ is the one that says it is valid. |

</div>

### What Spryker keeps and sends

Spryker keeps a copy of each configuration on the line:

- Configurator key
- Configuration: a CPQ reference or the full document
- Display data
- Completeness
- Prices and available quantity

With Configuration stock, the available quantity is the stock the CPQ reports for the configuration; the cart quantity cannot exceed it.

Wishlists, shopping lists and order history show their copy as stored, so its price and stock can be out of date.

When the item enters the cart, On-demand validation refreshes the copy from the CPQ; without On-demand validation, the stored copy enters the cart as it is. The gateway sends customer reference, store, locale, currency and price mode to the configurator; the project adds company, business unit and merchant when the CPQ prices by them.

## What to establish about the CPQ

To integrate as a configurator, the CPQ needs a Configurator UI that hands the finished configuration back, or a
Configuration API to drive a configuration step by step. The Configuration API is any API that does this: the CPQ's
own API or an adapter in front of it. The Configurator UI enables the embedded pattern, the Configuration API the
headless pattern. With neither, its products are sold as Spryker catalog products.

The embedded pattern needs an adapter on the configurator side that connects the configurator to the Spryker
configurator gateway. The adapter runs on the CPQ side. Agree early whether the CPQ vendor or the project builds and
operates it. The
[configuration process flow](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html)
describes the contract the adapter implements, and
[Create a product configurator](/docs/pbc/all/product-information-management/latest/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html)
shows how to build one on its own host.

<div class="width-100">

| Capability | If yes | If no |
|---|---|---|
| **On-demand validation:** confirms stored or submitted configurations, their prices and, with Configuration stock, their stock | Spryker revalidates at every cart write, request for quote and order | Spryker treats a committed configuration as final; a price or stock change in the CPQ reaches Spryker only when the buyer configures again |
| **Stored configurations:** restorable by identifier | Spryker keeps the identifier | Spryker keeps the full configuration and sends it back as the start state |
| **Bill of materials:** manufacturing output per configuration | The order handoff carries it | The ERP derives it from the configuration |
| **Configurator UI:** runs on its own host and hands a finished configuration back to a URL | Embedded pattern possible | Headless |
| **Configuration API:** start, set value, state with conflicts and completeness, commit | Headless pattern possible | Embedded |
| **Configuration pricing:** price for customer, company, store, currency, price mode and quantity | The CPQ is the price authority | The configurator's indicative price applies when its result carries one, otherwise the catalog price; negotiation sets the final price |
| **Quote API:** quotes with readable or pushed status | CPQ quote possible | Spryker request for quote owns the quote |
| **Server authentication** for server-to-server calls | Every server-side call authenticates at the CPQ | The CPQ accepts server-side calls without authentication |
| **Licence metric:** how the CPQ vendor charges for API use, for example per call or per session | CPQ calls driven by storefront traffic count against it | — |
| **Configuration stock:** available quantity per configuration, from the CPQ or the ERP behind it | The CPQ is the stock authority | Spryker availability of the concrete product applies |

</div>

## Configurator patterns

The integration takes two independent decisions. The configurator pattern, described in this section, decides how the
buyer configures a product and how the configuration reaches Spryker. The [quote pattern](#quote-patterns) decides where
the price of a configured cart is negotiated. Each configurator pattern works with either quote pattern.
[How to choose](#how-to-choose-the-configurator-pattern) gives the triggers for the configurator pattern.

The first deciding question: **who renders the configuration UI?**

<div class="width-100">

| | Embedded configurator | Headless CPQ |
|---|---|---|
| UI | The configurator's own UI, on its own host | Spryker storefront or a separate frontend |
| Connection | Spryker configurator gateway: redirect to the configurator, signed result posted back | Yves or the Storefront API calls the CPQ Configuration API for every selection, directly or through the Backend Gateway |
| Fits when | The CPQ team maintains the UI (guided steps, visualisation) and the journey can hand the buyer over | The UI follows the storefront's design system, the frontend is composable, or each selection needs Spryker data |
| What it costs | A handover in the journey; the adapter; an API-only frontend builds the handover itself | The full configuration UI is project-built; one synchronous CPQ call per selection, so agree a response-time target per selection with the CPQ vendor and show an error the buyer can retry when a call fails |

</div>

### Embedded configurator

The storefront asks the adapter for a redirect URL, the buyer configures in the configurator UI, and the configurator
posts the signed, timestamped result back. Spryker stores it where the journey started: the product page, a cart line, a wishlist item or a
shopping-list item.

{% comment %}
Diagram source (Mermaid). The SVG is hosted on S3.
After editing, update the handwritten SVG to match this source,
then re-upload it under the same file name.

flowchart LR
    Buyer((Buyer))
    subgraph K[Spryker]
        Y[Storefront<br/>configurator gateway]
        Z[Zed<br/>cart, RFQ, checkout, order]
    end
    subgraph C[CPQ side]
        A[Adapter]
        UI[Configurator UI]
        E[CPQ engine]
    end
    Buyer -->|1 Configure| Y
    Y -->|2 Request redirect URL| A
    A --> E
    Y -->|3 Redirect| UI
    Buyer -->|Configures in the configurator UI| UI
    UI --> E
    UI -->|4 Signed result via browser| Y
    Y -->|5 Add or replace line| Z
    Z -.->|6 Validate, price and check stock| E
{% endcomment %}
![Embedded configurator pattern: the storefront configurator gateway requests a redirect URL from the CPQ adapter, redirects the buyer to the configurator UI, receives the signed result through the browser, and adds or replaces the line in Zed, which can validate, price and check stock with the CPQ engine](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-embedded-configurator.svg)

### Headless CPQ

Yves or the Storefront API calls the CPQ for every selection and can read price and stock from it. A read that needs
only the configuration runs directly from Yves or the Storefront API, which saves a hop. A call that needs cart or
customer data from Zed runs through the Backend Gateway. The browser does not call the
CPQ in this pattern, so CPQ credentials stay server-side. On commit, the configuration is added to the cart line in
Zed; from there the line behaves like an embedded one.

Validation runs in Zed by default. A project can add earlier checks in Yves or the Storefront API to give the buyer
faster feedback, but Spryker relies on the check in Zed.

If the configuration UI must talk to the CPQ from the browser, for example for the CPQ's own visualisation, use
the embedded pattern: the buyer works in the configurator
UI, and Spryker receives only the finished configuration.

In both diagrams, dotted arrows run with On-demand validation, see [Revalidation](#revalidation).

{% comment %}
Diagram source (Mermaid). The SVG is hosted on S3.
After editing, update the handwritten SVG to match this source,
then re-upload it under the same file name.

flowchart LR
    Buyer((Buyer))
    subgraph K[Spryker]
        F[Yves or<br/>Storefront API]
        Z[Zed<br/>cart, RFQ, checkout, order]
    end
    E[CPQ API]
    Buyer -->|1 Configure| F
    F -->|2 Configuration calls, price, stock| E
    F -->|3 Add configured line| Z
    Z -.->|4 Validate, price and check stock| E
{% endcomment %}
![Headless CPQ pattern: the buyer configures through Yves or the Storefront API, which make the Configuration API calls to the CPQ API, directly or through the Backend Gateway, and read price and stock, then add the configured line to the cart in Zed; Zed can validate, price and check stock with the CPQ API](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-headless.svg)

### How to choose the configurator pattern

These rules are fixed:

- No Configurator UI → go headless.
- No Configuration API → embedded.

**Default: embedded.** It reuses the UI the CPQ team already maintains and the most Spryker functionality.

**Deviate to headless when:**

- The UI must follow the storefront's design or accessibility rules.
- The buyer configures many products in one journey, and a handover to the configurator for each product slows the
  buyer down.
- The frontend is composable.
- The configurator UI is built for internal users only.
- Each selection needs Spryker data, such as Spryker stock or customer prices.

Both patterns, from one or several systems, can run side by side: the configurator key on each product decides which configurator serves it.

## Quote patterns

The quote pattern decides where the price of a configured cart is negotiated. Both quote patterns start from a cart
with complete configurations and end in a locked cart that checkout places as an order.

{% comment %}
Diagram source (Mermaid). The SVG is hosted on S3.
After editing, update the handwritten SVG to match this source,
then re-upload it under the same file name.

flowchart LR
    Buyer((Buyer))
    subgraph K[Spryker]
        C[Cart with<br/>configured lines]
        R[Request for quote<br/>agent negotiates]
        L[Locked cart]
        O[Checkout and order]
    end
    subgraph Q[CPQ side]
        CQ[CPQ quote<br/>sales negotiates]
    end
    Buyer --> C
    C -->|Spryker request for quote| R
    R -->|Accept| L
    C -.->|CPQ quote| CQ
    CQ -.->|Accept: read quote| L
    L --> O
    O -.->|Check quote status| CQ
{% endcomment %}
![Quote patterns: with Spryker request for quote, an agent negotiates in Spryker and acceptance turns the request into a locked cart; with CPQ quote, sales negotiates in the CPQ, and on acceptance Spryker reads the quote into a locked cart; checkout places the order and checks the CPQ quote status](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-quote-patterns.svg)

<div class="width-100">

| | Spryker request for quote | CPQ quote |
|---|---|---|
| Who negotiates | A Spryker agent | Sales, in the CPQ or its CRM |
| Fits when | Spryker agents handle quotes, or the CPQ has no Quote API | Quotes need the CPQ approval workflow or documents, or sales works in the CPQ or its CRM |
| What it costs | No CPQ quote integration | Quote operations, status handling and blocking Spryker requests for quote |

</div>

**Default: Spryker request for quote.** A CPQ without a Quote API always uses it.

**Spryker request for quote.** A request is built from a cart. The agent changes price and quantity; configuration
changes go back to the buyer's cart. Acceptance turns the request into a locked cart with the negotiated prices.

**CPQ quote.** The project blocks Spryker requests for quote for every cart with a configured line, including carts
that mix configured and catalog lines. When the buyer accepts, Spryker reads the quote through the Quote API and writes the quoted lines
and prices into a locked cart with quote reference, status and validity. Changes in the CPQ after that reach Spryker
when the CPQ pushes the status or when checkout reads it again; checkout rejects an expired or withdrawn quote.

## What every integration must get right

### Where integration logic runs

**In every configurator and quote pattern, cart, order and validation logic runs in Zed.** In the headless pattern,
Yves or the Storefront API can also call the CPQ directly for configuration steps, price and stock. Interactive calls,
such as a configuration step or reading an accepted CPQ quote, are synchronous.

**Quote status, bill of materials and the order handoff are asynchronous.** Zed runs them as queue jobs or console
commands by default. When the CPQ can push quote status and bill of materials, it calls Spryker through webhooks
instead. When the customer already runs an integration platform for ERP traffic, route these flows through it.

### Price and stock

**Before configuring, the buyer sees the base product's catalog price and the availability of the concrete
product.** From the cart on, the configuration price from the CPQ applies, and with Configuration stock, the available
quantity from the CPQ.

**When the CPQ reports the available quantity of a configuration on request, Spryker can ask for it at any step.**
Otherwise, On-demand validation confirms stock together with the price.

**When the CPQ provides no price and no quote process is set up, the project can implement an indicative price.**
Without one, the catalog price of the base product applies.

**A negotiated price overrides the CPQ price.** It is set as the item source price; a locked cart keeps it, and
unlocking falls back to the CPQ price. A negotiated quote does not change the stock.

**The CPQ applies ERP contract prices and ERP stock** itself or by calling the ERP.

**Decide per project whether Spryker discounts apply to configured lines.** When the CPQ already applies contract
prices, exclude configured lines so that the price is not discounted twice.

**Spryker does not reserve stock it does not own.** The CPQ or the ERP reserves it when it receives the order at the
order handoff. Until then, two buyers can order the same last units; the order placement check narrows that window but
does not close it.

### Revalidation

On-demand validation is optional: not every CPQ offers it, and whether a project uses it is a decision per project.

With On-demand validation, Spryker confirms configuration, price and stock at every cart write (add, replace, move
from a list, reorder), at request-for-quote creation and before order placement. When the CPQ reports a change:

- **Changed price:** the order is blocked, and the buyer sees the new price.
- **Stock below the cart quantity:** the order is blocked, and the buyer sees the available quantity.
- **Invalid configuration:** the buyer goes back to the configurator.

A price validity returned by the CPQ lets the check skip calls while it lasts. Without On-demand validation, the
committed configuration is final, and the buyer reconfigures a reorder.

### Trust and security

Configure the gateway signing key per environment;
[Technical deep dive: Security](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration-technical-deep-dive.html#security)
describes it. By default Spryker rejects a signed result older than 60 seconds, which limits replay, so keep the clocks
of Spryker and the adapter host in sync.

Authenticate the gateway request to the adapter: allow calls from Spryker only, or add a token.

Webhooks from the CPQ reach a Spryker Backend API resource; authenticate the CPQ as an API client.

CPQ credentials stay server-side, in each Spryker application that calls the CPQ, and never reach the browser. The
customer reference stands in for names and addresses.

Without Server authentication, put authentication in front of the CPQ, for example in an API gateway.

### CPQ outage

When the CPQ is down:

- Starting or changing a configuration fails.
- Order history, Back Office and returns keep working from the stored configuration.
- At cart write, the project blocks the write, or accepts it and rechecks before the order.
- At order placement, the project refuses the order with an error until the CPQ answers, or, with On-demand
  validation, places it unconfirmed, revalidates it in the background and notifies the buyer of the outcome.

### Orders placed during an outage

When the background revalidation finds a changed price, missing stock or an invalid configuration, the project team
decides the outcome; Spryker recommends one of these options, with hold as the default:

- **Hold (default):** the order waits until the buyer accepts the change or cancels. The buyer decides, and the order
  stays transparent.
- **Cancel:** the order is cancelled, and the buyer is asked to order again.
- **Keep the price:** for a changed price only, the order goes ahead at the original price. Choose it only when
  finance accepts the margin risk. Missing stock or an
  invalid configuration always leads to hold or cancel.

### Load

- **Bulk calls:** Spryker processes carts in bulk, so revalidation sends all configured lines of a cart in one call
  when the CPQ accepts that. A CPQ that validates one configuration per call needs one call per configured line: check the number of lines
  times the call time against the project's response-time requirements.
- **Retries:** retry read calls only.
- **Licence:** calls driven by storefront traffic count against the Licence metric. Size it against cart writes ×
  configured lines and buyer sessions.
- **Logging:** log every CPQ call with a correlation ID.

### Order handoff

- **Configuration:** with Stored configurations, the order passes a reference to the stored configuration to the ERP;
  otherwise it passes the full document.
- **Bill of materials:** with Bill of materials, the order also passes the bill of materials. After the order is
  placed, the order's state machine in Zed fetches it from the CPQ, and the ERP export waits until every configured
  item has one. A timeout retries the fetch; the project sets the number of attempts after which the order moves to an
  error state for the Back Office team.

[Order amendment](/docs/pbc/all/order-management-system/latest/base-shop/order-amendment-feature-overview.html)
and reorder load the order into a cart with each configuration kept, marked incomplete and without a configuration price. With
On-demand validation, the project verifies and prices the configuration again, so the line stays orderable;
otherwise the buyer configures the item again. For amendment, the project can apply the original order price per configured line instead.
[Technical deep dive: After the order](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration-technical-deep-dive.html#after-the-order)
describes the plugins.

## What the project builds

The [Configurable Product feature](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html)
already stores a price and an available quantity per configuration, imports preconfigured values, shows the
configuration in the Storefront and the Back Office, and ships an example configurator that can be enough for simple
products without a CPQ. This is the scope a project plans on top of it
([Install the Product Configuration feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-configuration-feature.html)). [Extension points](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration-technical-deep-dive.html#extension-points) names the plug-in point for each.

<div class="width-100">

| Need | Pattern | Why |
|---|---|---|
| Configurator adapter for the gateway contract | Embedded | Connects the CPQ's UI to the Spryker configurator gateway |
| Configurator host and context per configurator key | Embedded | Each CPQ model is reached at its host with the buyer's commerce context |
| Configuration UI, entry points and CPQ client | Headless | The frontend renders the configuration; the CPQ credentials stay server-side |
| Display of a configuration | Both | Cart, order and Back Office show what the buyer chose |
| Revalidation at cart write, request for quote and checkout, with On-demand validation | Both | The CPQ confirms configuration, price and stock before Spryker relies on them |
| Verified and priced configurations on reorder and amendment, with On-demand validation | Both | Reordered and amended lines stay orderable |
| Background revalidation of orders placed during a CPQ outage, and buyer notification | Both | Orders placed unconfirmed are confirmed or rejected later |
| Amendment price strategy per configuration | Both | Each configured line keeps its own original price |
| CPQ quote operations, status, and blocking Spryker requests for quote | CPQ quote | Quotes stay in the CPQ |
| Discounts on configured lines | Both | The project decides whether Spryker discounts apply |
| CPQ health check | Both | Operations sees a CPQ outage first |

</div>
