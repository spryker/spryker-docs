---
title: Integrating an external CPQ with Spryker
description: Plan a CPQ integration with Spryker - see which system owns configuration, price, stock and quotes, choose the configurator and quote patterns, and learn the rules that always hold.
last_updated: Dec 17, 2026
template: concept-topic-template
---

This guideline shows how to connect an external CPQ to Spryker. The CPQ keeps the configuration rules and usually the
price, and Spryker runs the cart, checkout and order. The guideline walks through the two key decisions: who renders
the configuration UI, and where the quote is negotiated. For each decision, it names the option that needs the least
build in Spryker, and the risks to plan for.

## At a glance

Products that buyers assemble from many options need a CPQ to guide the configuration, then validate and price each
combination. The CPQ keeps the configuration rules and usually the price. Spryker gives your buyers the journey around
it: cart, request for quote, checkout, order and reorder.

- **Who owns what:** the CPQ owns the configuration rules and, when it offers them, the price and stock of a
  configuration. Spryker owns the cart, checkout, the order and its handoff. A negotiated price overrides the
  configuration price.
- **Decision 1, who renders the configuration UI:** embedded (least to build in Spryker) uses the CPQ's own
  UI. With headless, your team builds the configuration UI.
- **Decision 2, where the quote is negotiated:** Spryker request for quote (least to build in Spryker), or
  the CPQ quote, when sales negotiates in the CPQ.
- **Smaller decisions, with defaults that need the least build:** the CPQ vendor runs the adapter, Spryker
  revalidates once before order placement (with On-demand validation), orders fail while the CPQ is down, and Spryker discounts apply to configured
  lines.
- **What you build:** the adapter (embedded, when the CPQ vendor offers none) or the configuration UI (headless), the
  product import, the configuration display, the revalidation, the order export, and, with the CPQ quote, the
  quote synchronization. See [What the project builds](#what-the-project-builds).
- **Risks to plan for:**
  - While the CPQ is down, revalidation and the CPQ quote status check stop orders with configured cart items.
  - With Configuration stock, two buyers can order the last units of a configuration, until the CPQ side
    reserves the stock at order handoff.
  - With a CPQ licensed per call, or one that validates one line per call, cost and wait time grow with the
    configured products per cart.

This guideline applies to Spryker projects using release 202604.0 or newer.

## Scope

This guideline covers the connection between Spryker and the CPQ. Spryker's
[Configurable Product feature](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html)
already carries a configuration from the configurator through cart, wishlist, shopping list, request for quote,
order and reorder. Asset-based ordering and subscriptions (renew, modify, terminate an installed configuration) are out of
scope.

Spryker also ships an
[example product configurator](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#example-product-configurator)
that works without a CPQ: a Back Office user uploads a JSON configuration per product with its option groups, rules and
prices, and buyers configure the product on the storefront. Its limits: one option per option group, rules that only
exclude or require options of other groups. The feature ships with *an example* of the configurator application that is not ready for production use: it evaluates prices and
rules only in the browser, see
[Limitations of the example product configurator](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#limitations-of-the-example-product-configurator).
It can be a simpler first step before the CPQ is connected, when two conditions hold: the rules of the products fit it,
and the project plans the work to make the configurator application ready for production, at least to calculate and
validate the price on the server.

## What always holds

### Process map

Each process of a CPQ has one owner. The table shows where each process lands in Spryker, and which way the data goes.
Where the owner depends on the landscape, the cell gives the default owner and the condition that moves it.

<div class="width-100">

| CPQ process | Spryker feature | Owner | Direction and timing | Mechanism |
|---|---|---|---|---|
| Product model data | [Configurable Product](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#creating-configurable-products) | CPQ; the ERP when it masters product data for both systems | CPQ or ERP → Spryker, asynchronous, on model change | Spryker data import of an export from the CPQ or the ERP |
| Configure | [Configurable Product](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#how-a-spryker-shop-interacts-with-a-product-configurator) | CPQ | Buyer ↔ CPQ, synchronous, per selection | Embedded UI (embedded), API call (headless) |
| Validate a configuration | [Checkout](/docs/pbc/all/cart-and-checkout/latest/base-shop/feature-overviews/checkout-feature-overview/checkout-feature-overview.html) | CPQ | Spryker → CPQ, synchronous, at the [revalidation points](#revalidation-and-outage) | API call, with On-demand validation |
| Price a configuration | [Configurable Product](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#price-calculation-in-a-product-configurator) | CPQ, with Configuration pricing; otherwise the [catalog price](/docs/pbc/all/price-management/latest/base-shop/prices-feature-overview/prices-feature-overview.html) | CPQ → Spryker, synchronous, with the configuration result | Embedded UI or API call |
| Stock of a configuration | [Configurable Product](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#availability-calculation-in-a-product-configurator) | CPQ, with Configuration stock; otherwise [Spryker availability](/docs/pbc/all/warehouse-management-system/latest/base-shop/inventory-management-feature-overview.html) | CPQ → Spryker, synchronous, with the configuration result | Embedded UI or API call |
| Negotiate a quote | [Request for Quote](/docs/pbc/all/request-for-quote/latest/request-for-quote.html) | Spryker; the CPQ when the integration uses the CPQ quote | Both ways, asynchronous, on each status change | API call, webhook (CPQ quote) |
| Place and hand off the order | [Order Management](/docs/pbc/all/order-management-system/latest/base-shop/order-management-feature-overview/order-management-feature-overview.html) | Spryker | Spryker → the system that fulfills the order, usually the ERP, asynchronous, after order placement | Export or queue job |
| Bill of materials | stays in the external system | CPQ | CPQ → the system that manufactures, usually the ERP | Outside Spryker |
| Reorder and amend | [Reorder](/docs/pbc/all/customer-relationship-management/latest/base-shop/reorder-feature-overview.html), [Order Amendment](/docs/pbc/all/order-management-system/latest/base-shop/order-amendment-feature-overview.html) | Spryker; the buyer configures again by default, or the CPQ confirms the configuration with On-demand validation | Spryker → CPQ, synchronous, at cart write | API call, with On-demand validation |

</div>

### Data map

Some CPQ objects have a Spryker equivalent, and Spryker keeps a copy. Others stay in the CPQ, and Spryker keeps only a
reference or nothing.

<div class="width-100">

| CPQ object | Spryker object | Note |
|---|---|---|
| Configuration model | Configurable product | One concrete product per model; its configurator key names the configurator that serves it. |
| Configuration | Item with a configured product | Each line keeps the configurator key, the configuration or, with Stored configurations, its identifier, the display data, the completeness, the prices and the available quantity. Only the configurator changes it. |
| Configuration price per currency and price mode | Configured product price | Spryker picks the price for the buyer's currency from the stored set; see [Price](#price). |
| Buyer context: customer reference, company, business unit, store, currency | Customer, company and business unit | Spryker masters it and sends it to the CPQ with each call; the CPQ prices by it. |
| Quote | Quote request, or a locked cart with the quote reference | The quote request with Spryker request for quote; the locked cart with the CPQ quote. |
| Quote approval workflow | no equivalent | Stays in the CPQ. Spryker sees only the quote status. |
| Proposal document | no equivalent | Stays in the CPQ. The project can link it from the locked cart. |
| Bill of materials | no equivalent | Stays in the CPQ and goes to the system that manufactures. The order carries the configuration it is derived from. |

</div>

### Rules

These rules hold in every pattern. Everything else is negotiable per project: the pattern, the quote owner, the price
authority, the revalidation points, price caching, and whether Spryker discounts apply to items with a configured product.

<div class="width-100">

| Rule | Why |
|---|---|
| Configuration rules run only in the CPQ. | The CPQ is the single source of the product model. A second rule engine drifts with every model change. |
| Spryker never takes a price, stock or completeness posted by a browser or API client as given. It takes them only from a signed configurator result, a server-side call to the CPQ, or the catalog. | A client can change what it posts. |
| A negotiated price overrides the configuration price. | One price authority per step. The configuration price is the start price for negotiation. |
| The order keeps the configuration and its display data. | Order history, the Back Office, returns and the order handoff work without the CPQ. |

</div>

## What to establish about the CPQ

Establish these capabilities before you choose a pattern. Each answer rules out options or adds project work.

<div class="width-100">

| Capability | If yes | If no |
|---|---|---|
| **Configurator UI:** runs on its own host and hands a finished configuration back to a URL | Embedded is possible | Headless only |
| **Configuration API:** start, set a value, read the state with conflicts and completeness, commit | Headless is possible | Embedded only |
| **On-demand validation:** confirms a stored configuration, its price and, with Configuration stock, its stock | Spryker can revalidate at the [revalidation points](#revalidation-and-outage) | A committed configuration is final until the buyer configures again |
| **Configuration pricing:** a price per company, store, currency, price mode and quantity | The CPQ is the price authority for Spryker. The CPQ may read prices from a system behind it, usually the ERP; that system is its source, not a second owner | The catalog price of the product applies, until negotiation sets the price |
| **Configuration stock:** an available quantity per configuration, from the CPQ or the system behind it | The CPQ is the stock authority; see [Stock](#stock) | Spryker availability of the product applies |
| **Stored configurations:** restorable by identifier | Spryker keeps the identifier | Spryker keeps the full configuration and sends it back as the start state |
| **Quote API:** quotes with readable or pushed status, that accept catalog products as quote lines | The CPQ quote is possible | Spryker request for quote only |
| **Bulk validation:** one call for all configured products of a cart | One call per cart write | One call per configured product; see [Load and license](#load-and-license) |
| **Server authentication** for server-to-server calls | Every server-side call authenticates at the CPQ | The customer puts authentication in front of the CPQ, for example an API gateway |
| **License metric:** how the vendor charges for API use, for example per call or per session | Storefront traffic counts against it; see [Load and license](#load-and-license) | — |

</div>

## Configurator patterns

The first decision is **who renders the configuration UI**. Each configurator pattern works with each
[quote pattern](#quote-patterns).

### Embedded

{% comment %}
The SVG is hosted on S3. After editing the Mermaid source in the details block below the image,
update the handwritten SVG to match it, then re-upload it under the same file name.
{% endcomment %}
![Embedded configurator pattern, sequence: the buyer starts to configure in the storefront; the configurator gateway requests the redirect URL from the adapter, which prepares the session with the CPQ engine; the gateway redirects the buyer to the configurator UI, which gets the rules, the price and the stock from the CPQ engine; the buyer's browser posts the signed, time-stamped result to the gateway, which adds or replaces the line in Zed; with On-demand validation, Zed validates, prices and checks the stock with the CPQ engine](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-embedded-configurator-sequence.svg)

<details>
<summary>Diagram Configurator pattern: Embedded source (Mermaid)</summary>

```mermaid
sequenceDiagram
    actor Buyer
    box Spryker
        participant Y as Storefront<br/>configurator gateway
        participant Z as Zed
    end
    box CPQ side
        participant A as Adapter
        participant UI as Configurator UI
        participant E as CPQ engine
    end
    Buyer->>Y: Configure
    Y->>A: Request the redirect URL
    A->>E: Prepare the session
    A->>Y: Redirect URL
    Y->>Buyer: Redirect to the<br/>configurator UI
    Buyer->>UI: Configure
    UI->>E: Rules, price, stock
    UI->>Buyer: Signed, time-stamped result
    Buyer->>Y: Post the signed result
    Y->>Z: Add or replace the line
    opt On-demand validation
        Z->>E: Validate, price, check stock
        E->>Z: Validity, current price, stock
    end
```

</details>

The configurator gateway is the Spryker storefront component that sends the buyer to the configurator and receives
the result. The buyer configures in the CPQ's configurator UI, and the configurator posts a signed, time-stamped result back
through the browser. Spryker stores the result where the journey started: the product page, a cart line, a wishlist
item or a shopping-list item. The
[configuration process flow](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html)
describes the contract that the adapter implements. **Default:** the CPQ vendor or its partner builds and runs the
adapter on the CPQ side, which needs no build in Spryker. The project builds and runs it when the vendor offers none, on a host of its own; Spryker PaaS can host it next to the
shop.

### Headless

{% comment %}
The SVG is hosted on S3. After editing the Mermaid source in the details block below the image,
update the handwritten SVG to match it, then re-upload it under the same file name.
{% endcomment %}
![Headless CPQ pattern, sequence: for each selection, Yves or the Storefront API sends the selection to the CPQ API server-side and gets back the valid options, the completeness, the price and the stock; on commit, they add the configured product to the cart in Zed; at checkout, they place the order in Zed; with On-demand validation, Zed validates, prices and checks the stock with the CPQ API before order placement by default, and at cart write as an alternative scenario](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-headless-sequence.svg)

<details>
<summary>Diagram Configurator pattern: Headless source (Mermaid)</summary>

```mermaid
sequenceDiagram
    actor Buyer
    box Spryker
        participant F as Yves or<br/>Storefront API
        participant Z as Zed
    end
    box CPQ side
        participant E as CPQ API
    end
    loop Each selection
        Buyer->>F: Select an option
        F->>E: Selection, server-side
        E->>F: Valid options, completeness, price, stock
    end
    Buyer->>F: Commit the configuration
    F->>Z: Add configured product to cart
    opt On-demand validation at cart write: alternative scenario
        Z->>E: Validate, price, check stock
        E->>Z: Validity, current price, stock
    end
    Buyer->>F: Check out
    F->>Z: Place order
    opt On-demand validation before order placement: default
        Z->>E: Validate, price, check stock
        E->>Z: Validity, current price, stock
    end
```

</details>

The storefront or the Storefront API calls the CPQ server-side for each selection, so the CPQ credentials never reach
the browser. On commit, Spryker adds the configuration to the cart line. From there, the line behaves like an embedded
one. When the CPQ provides a Configurator UI and the configuration must call the CPQ from the browser, for example
for the CPQ's own visualization, use embedded, even when a reason for headless applies.

### Choose the configurator pattern

When the CPQ provides no Configurator UI, the integration uses headless. When the CPQ provides no Configuration API,
the integration uses embedded.

**Default: embedded.** It needs the least to build in Spryker: Spryker ships the configurator gateway, and the
configurator UI already exists. It costs an adapter and a handover in the buyer journey. Headless costs the full
configuration UI and one synchronous CPQ call per selection.

Choose headless instead when:

- The UI must follow the storefront design or accessibility rules.
- The buyer configures many products in one journey, and a handover per product slows the buyer down.
- The frontend is composable: a separate frontend calls Storefront API.
- Each selection needs Spryker data, such as customer prices.

Both patterns, from one or several CPQs, can run side by side: the configurator key on each product decides which
configurator serves it.

## Quote patterns

The second decision is **where the quote is negotiated**. Both patterns end in a locked cart that checkout places as an
order. The buyer cannot change the lines or prices of a locked cart.

### Spryker request for quote

{% comment %}
The SVG is hosted on S3. After editing the Mermaid source in the details block below the image,
update the handwritten SVG to match it, then re-upload it under the same file name.
{% endcomment %}
![Spryker request for quote, sequence: the buyer prepares the cart and configures a product in the CPQ configurator, which returns the configuration result with the price and the stock to Spryker; the buyer sends a request for quote; in the quote negotiation loop, Sales revises the price and the quantity, as an optional suggested project solution Sales re-configures a product of the request in the configurator, and the buyer gets the revised request and revises it again or agrees; the buyer converts the request to a locked cart, reviews the locked cart, and places the order; with On-demand validation, Spryker validates the configuration with the CPQ; Spryker places the order and closes the request](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-quote-spryker-rfq-sequence.svg)

<details>
<summary>Diagram Quote pattern: Spryker request for quote source (Mermaid)</summary>

```mermaid
sequenceDiagram
    actor Buyer
    actor Sales
    box Spryker
        participant K as Spryker
    end
    box CPQ side
        participant CFG as Configurator
    end
    Buyer->>K: Prepare the cart
    Buyer->>CFG: Configure a product from the cart
    CFG->>K: Configuration result: configuration, price, stock
    Buyer->>K: Send a request for quote
    loop Quote negotiation
        Sales->>K: Revise the price and the quantity
        opt Suggested project solution
            Sales->>CFG: Re-configure a product of the request
            CFG->>K: Configuration result to the request
        end
        K->>Buyer: Revised request
        Buyer->>K: Revise again, or agree
    end
    Buyer->>K: Convert to cart: locked cart
    Buyer->>K: Review the locked cart
    Buyer->>K: Place order
    opt On-demand validation
        K->>CFG: Validate the configuration
        CFG->>K: Validation result
    end
    Note over K: Order placed, request closed
```

</details>

The buyer configures each product in the CPQ, and the cart stores the configuration result. With Configuration
pricing and Configuration stock, the result carries the price and the stock of the configuration. The buyer sends a
request for quote from the cart.

The buyer and the Sales person negotiate the request in Spryker. The Sales person revises the request: changes the price and the quantity,
and the negotiated price overrides the configuration price. The buyer gets the
revised request back and can revise it again. Each revision creates a new version of the request.

Spryker does not open the configurator from a request for quote, for the buyer or for Sales person. The project
may enable new flow: Sales person re-configures a product of the request in the CPQ configurator. The
project builds a configurator entry point for quote request items and stores the result in the request version. The
project also decides which price wins: the negotiated price or the price of the new configuration.

When the buyer agrees with the request, the request is converted to a locked cart with the negotiated prices and configuration. The buyer
reviews the locked cart and places the order at checkout. With On-demand validation, checkout first validates the configuration with the CPQ. 
The request then gets the `Closed` status.

### CPQ quote

{% comment %}
The SVG is hosted on S3. After editing the Mermaid source in the details block below the image,
update the handwritten SVG to match it, then re-upload it under the same file name.
{% endcomment %}
![CPQ quote, sequence: the quote starts from the cart, where the buyer requests a CPQ quote and Spryker creates it in the CPQ from the whole cart, or Sales creates it in the CPQ; in the quote negotiation loop, Sales negotiates in the CPQ with the approval workflow and proposal documents, and the CPQ sends each quote status change to Spryker; Sales releases the quote; the buyer accepts it, and Spryker reads the quote reference, status and validity into a locked cart; the buyer reviews the locked cart and places the order; Spryker checks the quote status in the CPQ before it places the order](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-quote-cpq-quote-sequence.svg)

<details>
<summary>Diagram Quote pattern: CPQ quote source (Mermaid)</summary>

```mermaid
sequenceDiagram
    actor Buyer
    actor Sales
    box Spryker
        participant K as Spryker
    end
    box CPQ side
        participant CQ as CPQ quote
    end
    alt Quote starts from the cart
        Buyer->>K: Prepare the cart
        Buyer->>K: Request a CPQ quote
        K->>CQ: Create the quote from the whole cart
    else Quote starts in the CPQ
        Sales->>CQ: Create the quote
    end
    loop Quote negotiation
        Sales->>CQ: Negotiate: approval workflow, proposal documents
        CQ->>K: Quote status change
    end
    Sales->>CQ: Release the quote to the buyer
    CQ->>K: Quote status: released
    Buyer->>K: Accept the quote
    K->>CQ: Read the quote
    CQ->>K: Quote: reference, status, validity
    Note over K: Locked cart with the quote reference
    Buyer->>K: Review the locked cart
    Buyer->>K: Place order
    K->>CQ: Check the quote status
    CQ->>K: Quote status
    Note over K: Order placed
```

</details>

Sales negotiates in the CPQ, with its approval workflow and proposal documents. The quote starts in one
of two ways:

- From the buyer's cart.
- In the CPQ: a sales representative creates the quote and releases it to the buyer.

On acceptance, Spryker reads the quote into a locked cart with the quote reference, status and validity. The project
blocks Spryker requests for quote for carts with a configured product, so a cart has one quote owner. The CPQ quote takes
the whole cart, catalog lines included, so the CPQ must accept catalog products as quote lines.
For carts without configured products we recommend to keep Spryker request for quote.

### Choose the quote pattern

When the CPQ provides no Quote API, the integration uses Spryker request for quote.

**Default: Spryker request for quote.** It needs the least to build in Spryker: the Request for Quote feature ships
the negotiation.

Choose the CPQ quote instead when:

- Quotes need the CPQ approval workflow or proposal documents.
- Sales representatives create quotes in the CPQ before the buyer has a cart.
- Sales already negotiates in the CPQ or the CRM connected to it.

## What every integration must get right

### Where the integration logic runs

Cart, validation and order logic runs in Zed in every pattern. The quote status and the order handoff are
asynchronous:

- **Default:** Zed runs them as queue jobs or console commands.
- **When the CPQ pushes the quote status:** the CPQ calls a Spryker Backend API resource.
- **When the customer already runs an integration platform:** route the asynchronous flows through it. The platform
  then owns their retries and monitoring.

Checkout reads the CPQ quote status again before order placement, so a missed status change does not place an expired
or withdrawn quote.

### Price

Before the buyer configures, the product page shows the catalog price of the product. From the cart on, the
configuration price applies. A negotiated price overrides it, and a locked cart keeps it.

**The configurator result carries a price per currency and price mode.** When the buyer changes the currency, Spryker
picks the price from this set. A change of company or business unit does not ask the CPQ again: with On-demand
validation, the next revalidation reprices the line; otherwise, the buyer configures again.

**Spryker discounts apply to items with a configured product by default.** This needs no project work. A discount is a promotion on
top of the configuration price, not a second price authority. When the CPQ already applies
contract prices, exclude items with a configured product from Spryker discounts, so the price is not discounted twice.

### Stock

Spryker does not reserve stock it does not own. With Configuration stock, the storefront shows the available quantity
the CPQ reports, and lowers the cart quantity to it when the buyer reconfigures a line. The cart still checks the
Spryker availability of the product, so mark the product as never out of stock, and let revalidation confirm the
quantity with the CPQ. The CPQ, or the system behind it, reserves the stock when it receives the order at the order
handoff. Without On-demand validation, nothing confirms the quantity after the configuration result, and the stock is
checked only at the order handoff. Until then, two buyers can order the same last units. Revalidation at order
placement narrows this window but does not close it. When the CPQ side rejects an order at handoff for missing stock,
the project moves the order to a state that the Back Office team resolves, for example by cancellation.

### Revalidation and outage

On-demand validation is optional. Without it, a committed configuration is final, and a change in the CPQ reaches
Spryker only when the buyer configures again.

**Default: revalidate once, before order placement.** It needs one call per order and the least to build in Spryker.
Add revalidation at cart write and at request-for-quote creation when the buyer must see a changed price or stock
before checkout. Price caching: the stored configuration price is the cache. When the CPQ returns a price validity,
revalidation skips the call while the price is valid.

When the CPQ reports a change, Spryker blocks the order: the buyer sees the new price or the available quantity, or
goes back to the configurator for an invalid configuration.

When the CPQ is down:

- Starting or changing a configuration fails.
- Order history, the Back Office and returns keep working from the stored configuration.
- **Default:** with revalidation or the CPQ quote, order placement fails with an error the buyer can retry. This needs
  no extra build. Without them, checkout does not call the CPQ and keeps working.
- **Alternative scenario:** when lost orders cost more than a later correction, place the order unconfirmed, revalidate it in the
  background, hold it, and cancel it when it stays invalid past the project's limit.

### Trust and security

- Configure the gateway signing key per environment. Spryker and the adapter share the key, so Spryker trusts
  every result the adapter signs, as it trusts the CPQ. Keep the key secret on both sides. Spryker rejects a signed result older than 60 seconds, so keep
  the clocks of Spryker and the adapter host in sync.
- Allow the adapter to accept calls from Spryker only, or add a token.
- Keep the CPQ credentials server-side, in each Spryker application that calls the CPQ: the storefront and the
  Storefront API with headless, and the backend for revalidation and quotes.
- Authenticate the CPQ as an API client when it pushes to Spryker.
- Send the customer reference, not names or addresses.

[Technical deep dive: Security](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration-technical-deep-dive.html#security)
describes the mechanisms.

### Load and license

A CPQ call takes time and, with a License metric per call, costs money. Before you set the revalidation points,
collect the inputs: configured products per cart, cart writes and sessions per day, the call time, and the license terms. Then check these points:

- **Bulk:** Spryker processes a cart in bulk, so revalidation sends all configured products of a cart in one call. A CPQ
  without Bulk validation needs one call per configured product. Multiply the number of lines by the call time, and check
  the result against the response-time requirement of your checkout.
- **License:** with a License metric per call, size the license against cart writes × configured products and buyer
  sessions.
- **Headless:** each selection is one synchronous call. Agree a response-time target per selection with the CPQ vendor.
- **Retries:** while the buyer waits, retry read calls only. The order handoff retries in the order's state machine,
  the Spryker order workflow; the project sets an error state for the Back Office team after the last attempt.

### After the order

The order keeps each configuration, so the order handoff passes it on: with Stored configurations, as a reference;
otherwise, as the full document. The system that manufactures gets the bill of materials from the CPQ.

Reorder and order amendment load the order into a cart with each configuration kept, but marked incomplete and without
a configuration price. **Default:** the buyer configures the item again. With On-demand validation, the project can
confirm and price the configuration again, so the line stays orderable.

## What the project builds

The Configurable Product feature already stores the price and available quantity of each configuration, shows the
configuration in the storefront and the Back Office through a template per configurator key, and carries it into the order
([Install the Product Configuration feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-configuration-feature.html)).
The project builds the rest.
[Technical deep dive: Extension points](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration-technical-deep-dive.html#extension-points)
names the extension point for each need.

<div class="width-100">

| Need | Pattern | Why |
|---|---|---|
| Adapter between the CPQ and the configurator gateway | Embedded, when the CPQ vendor offers none | Connects the configurator UI to Spryker |
| Configurator URL and buyer context per configurator key | Embedded | Each model is reached with the buyer's company, store and currency |
| Configuration UI and server-side CPQ client | Headless | The storefront renders the configuration; the credentials stay server-side |
| Product model import: configurator key and default configuration per product, and never out of stock with Configuration stock | Both | Spryker knows which configurator serves each product |
| Display template per configurator key | Both | Cart, order and Back Office show what the buyer chose |
| Revalidation before order placement, and at the other points you choose | Both, with On-demand validation | The CPQ confirms the configuration, the price and the stock before Spryker relies on them |
| Repricing on reorder and amendment | Both, with On-demand validation | Reordered lines stay orderable without a new configuration |
| Quote synchronization, the Backend API resource for pushed status, the status check at checkout, and the block on Spryker requests for quote | CPQ quote | The quote stays in the CPQ |
| Order export with the configuration to the system that fulfills the order, an error state after the last attempt, and a state for orders the CPQ side rejects | Both | The order handoff carries what the buyer configured |
| Exclusion of items with a configured product from discounts | Both, when the CPQ applies contract prices | The price is not discounted twice |
| Unconfirmed orders during an outage | Both, as an alternative scenario | Orders are confirmed or held later |

</div>

## Phasing

Start with the defaults: embedded, Spryker request for quote, and revalidation before order placement. You can also
start with the [example product configurator](#scope) for the products it covers, after the project makes its
configurator application ready for production, and connect the CPQ later. Each
alternative scenario adds to this scope without a rewrite:

- **Headless** replaces the configurator handover for the products that need it. The configurator key per product lets
  both patterns run side by side, and you roll back per product.
- **The CPQ quote** replaces Spryker request for quote for carts with configured products. To roll back, remove the block
  on Spryker requests for quote; quotes open in the CPQ finish there.
- **More revalidation points** and **unconfirmed orders during an outage** switch on and off per point.
- **Replacing the CPQ:** with embedded, the new CPQ needs a new adapter; with headless, the project rebuilds the
  configuration UI and the CPQ client against the new API. Stored configurations of the old CPQ stay on past orders.
