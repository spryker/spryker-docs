---
title: "Integrating an external CPQ with Spryker: technical deep dive"
description: Technical detail of a CPQ integration with Spryker - behavior per storefront step and pattern, data contracts, pricing, quoting, failure handling, security and extension points.
last_updated: Dec 1, 2026
template: concept-topic-template
---

The detail behind the [integration guideline](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html): what happens per step and pattern, and where the
project plugs in. It names CPQ capabilities as the guideline defines them. This document uses four:

- **On-demand validation:** the CPQ confirms a stored or submitted configuration, its price and its stock.
- **Stored configurations:** the CPQ restores a configuration by identifier.
- **Bill of materials:** the CPQ returns manufacturing output per configuration.
- **Configuration stock:** the CPQ returns the available quantity per configuration.

[What to establish about the CPQ](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#what-to-establish-about-the-cpq) lists all capabilities.

## Patterns

[Patterns](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#configurator-patterns) in the guideline describes both patterns and how to choose between them.

- **Embedded:** the configurator's own UI runs on its own host. The storefront asks an adapter on the CPQ side for a
  redirect URL through the
  [configurator gateway](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html),
  and the configurator posts the signed result back. The adapter is not part of Spryker: the CPQ side builds and hosts it.
- **Headless:** the Spryker storefront or a composable frontend renders the configuration UI, which the project builds.
  Yves or the Storefront API calls the CPQ Configuration API, directly or through the Backend Gateway, so CPQ
  credentials always stay server-side.
  [Headless CPQ](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#headless-cpq)
  in the guideline says which calls go which way.

## Steps by pattern

Differences only; shared behaviour in the middle column.

<div class="width-100">

| Step | Both | Embedded | Headless |
|---|---|---|---|
| Catalog and search | Base product listed with its catalog price | — | — |
| Product page | Shows the default configuration's display data, or the buyer's session configuration | Configure button posts to the gateway | Project route or resource opens the project UI |
| Start configuration | Context: customer, store, locale, currency, price mode (+ project: company, business unit) | Server-to-server request for a redirect URL, then redirect | Start call per product |
| Finish configuration | Instance carries configurator key, configuration, display data, completeness, prices, available quantity | Signed post back; signature, timestamp and mandatory fields checked; instance stored in session | Commit and price call from Yves or the Storefront API; the instance is built from the result |
| Add to cart | Line separated by instance hash; price and available quantity from the instance; project check validates, prices and checks stock through On-demand validation | Instance taken from the session | Instance added to the cart in Zed |
| Change a configured line | The new instance replaces the line | Reconfigure through the gateway from the cart | Project UI restores from a stored configuration with Stored configurations, otherwise from the full configuration |
| [Wishlist, shopping list](/docs/pbc/all/shopping-list-and-wishlist/latest/shopping-list-and-wishlist.html) | Instance stored with the item; not refreshed on open; checked when moved to the cart | Reconfigure through the gateway | Project UI |
| [Request for quote](/docs/pbc/all/request-for-quote/latest/request-for-quote.html) | Built from the cart; core checks completeness; project check validates and prices through On-demand validation; agent changes price and quantity; configuration changes go back to the buyer's cart | — | — |
| Checkout | Core blocks incomplete lines; project check validates, prices and checks stock before the order through On-demand validation; a changed price or stock below the cart quantity blocks and shows the new value | — | — |
| Order | Order item keeps key, configuration and display data; storefront, Back Office and returns show it | — | — |
| [Reorder](/docs/pbc/all/customer-relationship-management/latest/base-shop/reorder-feature-overview.html) | Configuration restored as incomplete for confirmation; with On-demand validation a project check revalidates and reprices; otherwise the buyer reconfigures | Reconfigure through the gateway | Project UI |

</div>

## The configured line

- **Product:** the concrete product that carries the configurator key in Spryker's product configuration data.
- **Configuration instance:** configurator key, configuration, display data, completeness flag, prices, available
  quantity, quantity. With Configuration stock, the available quantity is the stock the CPQ reports for the configuration.
- **Configuration:** stored and returned by Spryker as is. With Stored configurations, the CPQ's reference to the stored configuration; otherwise the full document. Spryker stores it on the cart, wishlist, shopping list and order.
- **Display data:** what storefront, Back Office and returns render. Rendering is project work per configurator key.
- **Line identity:** the group key gets the hash of the instance appended, so two configurations of one product stay
  two lines. When the CPQ prices a configuration independently of some product data, for example the quantity,
  exclude that data from the hash through `ProductConfigurationConfig::getConfigurationFieldsNotAllowedForEncoding()`.
  A change of that data then keeps the hash and the instance price, so Spryker does not call the CPQ again. The
  [B2B Demo Marketplace](https://github.com/spryker-shop/b2b-demo-marketplace) excludes quantity. Merchant and offer
  references are part of item identity.
- **Price:** the instance prices per currency and price mode, with optional volume prices. The cart takes the price
  whose instance hash matches the line. A source price on the item overrides it.
- **Stock:** the cart quantity cannot exceed the instance's available quantity. Without Configuration
  stock, Spryker availability of the concrete product applies. A negotiated quote changes the price, not the stock.

## Data contracts

The [configuration process flow](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html)
names the gateway fields, and
[Create a product configurator](/docs/pbc/all/product-information-management/latest/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html)
shows an adapter built against them.

**Gateway request** (Spryker → adapter, server-to-server JSON): configurator key, customer reference, store, locale,
price mode, currency, product SKU, item group key, current configuration and display data, quantity, wishlist or
shopping-list item identifier, source type, back URL, submit URL. Answer: success flag, redirect URL, message. The
project secures the request (see [Security](#security)).

**Gateway response** (configurator → Spryker, browser form post): configuration instance, SKU, item group key, customer
reference, source type, wishlist or shopping-list item identifier, timestamp, checksum. Mandatory: source type,
checksum, timestamp, configurator key. The checksum is a CRC32 of the posted data, encrypted with a key and
initialisation vector shared between Spryker and the adapter; the
[checksum section](/docs/pbc/all/product-information-management/latest/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html#configuratorpage)
shows the generator the adapter calls. Spryker rejects a timestamp older than 60 seconds.

**Prices in the instance:** per currency, a gross and a net amount for the default price type, plus optional price
data that carries volume prices.

**Configuration document:** owned and versioned by the configurator. Spryker stores and returns it unchanged.

**Identifier mapping:** the configurator key and default configuration per concrete product are imported into Spryker
product configuration data. The default configuration carries the CPQ model identifier; the adapter or CPQ client maps
SKU to model from it.

**Headless CPQ calls:** Configuration API: start, set value, state, commit, price; On-demand validation: validate; Stored
configurations: restore. Build the client on the
[ERP integration template](/docs/integrations/custom-building-integrations/erp-integration-template.html), with one
request and mapper per operation and credentials from the environment. Despite its name, the template is a generic
Spryker Client for calls to any third-party system: it provides the request builder, logging and failed-response
handling, and nothing in it is ERP-specific. Yves and the Storefront API call the client directly; Zed plugins and
business models get it through the module's dependency provider, as the template's own Zed plugins do. So all three
applications call the CPQ through one client without crossing layers. The client tells two error classes apart:

- **Business errors:** invalid selection, conflict, incomplete, price unavailable. The buyer sees them.
- **Technical errors:** timeout, unavailable, authentication. They stop the operation.

**CPQ quote handoff:** quote reference, status, validity, quoted lines with configuration reference and quoted price.

## Pricing

**The configuration instance is the price cache.** Price validity, when the CPQ returns one, goes into the
configuration so the project check can skip calls while it is valid.

**Decide per project how [Spryker discounts](/docs/pbc/all/discount-management/latest/base-shop/promotions-discounts-feature-overview.html)
treat configured items:** apply them, exclude configured items from discountable items, or delegate promotion codes to
the CPQ. By default, apply them: this needs no build. Exclude configured items only when the CPQ price already
contains customer discounts. The business owner of pricing decides.

**When the CPQ returns a price breakdown that cart or order must show,** aggregate it in a calculation plugin and store
it on the order item.

To lower the number of calls to the CPQ and still show prices to buyers, we recommend these prices per step:

<div class="width-100">

| Step | Price shown | Authority |
|---|---|---|
| Listing, product page before configuring | Catalog price of the base product | Spryker catalog |
| While configuring | Configurator's price | CPQ |
| Cart | Instance price, confirmed at every cart write through On-demand validation | CPQ |
| Request for quote | Instance price as start price; agent sets a source price | Agent |
| Accepted quote | Source price, kept by the locked cart | Negotiated |
| Quote unlocked | Source price cleared; instance price applies again | CPQ |
| Order placement | Instance price confirmed before the order through On-demand validation; a change blocks the order and shows the new price | CPQ |
| Reorder | Catalog price until revalidated through On-demand validation or reconfigured | CPQ after revalidation |

</div>

## Quoting

**[Spryker request for quote](/docs/pbc/all/request-for-quote/latest/request-for-quote.html).** A request is always created from a cart: each version stores a copy of the cart, and
creation is rejected for an empty one. The core rejects incomplete configurations at creation by buyer and agent; the
project validator adds revalidation through On-demand validation. Agents change price and quantity; a configuration change goes back to the
buyer's cart, where the buyer reconfigures through the configurator. Acceptance turns the version into a locked cart
that keeps the source prices. A composable frontend reads configured lines of a request from its cart.

**CPQ quote.** Spryker ships none of the CPQ quote path, so it is the largest optional block the project builds. Each
step below can become a story; [Extension points](#extension-points) gives the stack for each interface.

1. **Block Spryker request for quote:** carts with configured lines cannot create a Spryker request for quote —
   `QuoteRequestPreCreateCheckPluginInterface`.
2. **Quote operations:** the buyer requests and reads CPQ quotes through project entry points — Yves
   `RouteProviderPluginInterface` or storefront resources on API Platform.
3. **Acceptance:** reads the quote, writes the quoted lines with their source prices into the cart, stores quote
   reference, status and validity on the cart, and locks it — `QuoteExpanderPluginInterface`,
   `QuoteFacadeInterface::lockQuote()`.
4. **Status:** by default, read from the CPQ at checkout, which needs no inbound API or API client setup. When the
   storefront must show status changes as they happen, a
   [Backend API](/docs/integrations/spryker-api/backend-api/backend-api.html) resource receives them from the CPQ —
   Backend API route provider. The architect decides.
5. **Checkout guard:** a checkout pre-condition rejects an expired, withdrawn or unapproved quote —
   `CheckoutPreConditionPluginInterface`.
6. **Quote reference on the order** — `OrderExpanderPreSavePluginInterface`.
7. **Documents:** streamed through project routes in storefront and Back Office.
8. **Notifications:** quote mails — `MailTypeBuilderPluginInterface`.

## After the order

**The order item keeps configurator key, configuration and display data.** The order item price is the price the buyer
paid.

**Order management hands the configuration to the ERP with the order.** With Stored configurations, it hands over the
reference to the stored configuration, otherwise the full document. With Bill of materials, it adds the bill of
materials, fetched asynchronously. Both run in the order's
[state machine](/docs/pbc/all/order-management-system/latest/base-shop/state-machine-cookbook/state-machine-cookbook-state-machine-fundamentals.html):

- A project command fetches the bill of materials and stores it on the order item.
- A condition moves the order on once every configured item has one.
- A timeout event runs the command again; after the number of attempts the project sets, the order moves to an error
  state for the Back Office team.
- A second command exports the order to the ERP; the
  [ERP integration template](/docs/integrations/custom-building-integrations/erp-integration-template.html) ships one as
  a starting point.

**Cancellation and returns work per order item;** returns show the configuration.

**[Order amendment](/docs/pbc/all/order-management-system/latest/base-shop/order-amendment-feature-overview.html)
restores configured items in the amendment cart like reorder:** configuration kept, marked incomplete, without
configuration price; the order item saves the configuration as amended. To change a configuration after the order,
cancel the item and order it again with the new configuration.

### Orders placed during a CPQ outage

Without this block, the shop refuses orders while the CPQ is down. With it, the shop keeps taking orders and confirms
them later. It is an optional build of its own (states, commands, conditions and mails in the state machine), so decide
early whether the project needs it. It requires On-demand validation.

Every order passes the CPQ validation subprocess of the state machine before the bill of materials and the ERP export:

1. On enter of `new`, the order moves to `cpq start`.
2. On enter of `cpq start`, `Is order valid?` sends a valid order to `handoff` and any other order to
   `cpq needs validation`.
3. On enter of `cpq needs validation`, `CPQ Validate` runs, and the order moves to `cpq validated`.
4. On enter of `cpq validated`, `Is order valid?` sends a valid order to `handoff` and any other order to `on hold`.
5. From `on hold`, a timeout leads to `Is stuck longer than allowed?`: a stuck order moves to `cancelled`, and any
   other order returns to `cpq needs validation`.
6. A project command notifies the buyer of the outcome by mail. The order status in the order history shows the same
   outcome.

The diagram shows hold as the default.
[Orders placed during an outage](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#orders-placed-during-an-outage)
in the guideline describes the alternatives, cancel and keep the price.

{% comment %}
Diagram source (Mermaid). The SVG is hosted on S3.
After editing, update the handwritten SVG to match this source,
then re-upload it under the same file name.

stateDiagram-v2
    [*] --> new
    new --> cpq_validation : (onEnter)
    state "CPQ validation subprocess" as cpq_validation {
        state "cpq start" as cpq_start
        state "cpq needs validation" as cpq_needs_validation
        state "cpq validated" as cpq_validated
        state "on hold" as on_hold
        state is_valid_at_start <<choice>>
        state is_valid_after_validation <<choice>>
        state is_stuck <<choice>>
        [*] --> cpq_start
        cpq_start --> is_valid_at_start : (onEnter) Is order valid?
        is_valid_at_start --> cpq_needs_validation : No
        cpq_needs_validation --> cpq_validated : CPQ Validate (onEnter)
        cpq_validated --> is_valid_after_validation : (onEnter) Is order valid?
        is_valid_after_validation --> on_hold : No
        on_hold --> is_stuck : Timeout, for example 5 min - Is stuck longer than allowed?
        is_stuck --> cpq_needs_validation : No
    }
    is_valid_at_start --> handoff : Yes
    is_valid_after_validation --> handoff : Yes
    is_stuck --> cancelled : Yes
{% endcomment %}
![CPQ validation subprocess of the order state machine: on enter of new, the order moves to cpq start; a valid order moves to handoff, any other order to cpq needs validation; on enter, the command CPQ Validate moves it to cpq validated; a valid order moves to handoff, any other order to on hold; from on hold, a timeout checks whether the order is stuck longer than allowed: a stuck order is cancelled, any other order returns to cpq needs validation](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-outage-order-states.svg)

The project builds and configures these commands, conditions and timeouts:

- **`Is order valid?` (condition, `ConditionInterface`):** true when the last validation of the order succeeded, so the
  order can be processed without revalidation.
- **`CPQ Validate` (command, `CommandByOrderInterface`):** revalidates all configured items of the order through
  On-demand validation and stores the result. When the CPQ is offline, it does not fail, so the order always moves on
  to `cpq validated`. Spryker recommends writing a log entry or storing an error for the Back Office user.
- **`Is stuck longer than allowed?` (condition, `ConditionInterface`):** true when the order has spent longer than the project's limit in the
  CPQ validation subprocess. The default limit is 30 minutes.
- **Timeout from `on hold`:** sets how often the order is checked again. The project sets it on the transition in
  the state machine XML, for example `timeout="5 minute"`; Spryker recommends 5 minutes. When the interval must grow
  with each check, for example 1, 2, 4, 8 and 16 minutes, calculate it in a timeout processor plugin instead.

## Calls and limits

Revalidation sends all configured lines of a cart in one bulk call at every cart write, request for quote, order
placement and reorder. Keep the other calls within limits:

- Set timeouts per operation: short for interactive calls, longer for validation, longest for quotes and documents.
- Retry read calls only.
- Keep the configuration small: the cart, lists and order store it, and every cart load reads it.

Calls per step:

<div class="width-100">

| Step | Embedded | Headless |
|---|---|---|
| Start | 1 server-to-server call, then a redirect | 1 call |
| Each selection | 0 (inside the configurator) | 1 call |
| Finish | 0 (browser post) | 1 commit + 1 price |
| Cart write, with On-demand validation | 1 bulk validate-and-price call per cart | Same |
| Request for quote, order placement, with On-demand validation | 1 bulk call per cart | Same |
| Reorder or list to cart, with On-demand validation | 1 bulk call per cart | Same |

</div>

## Failure per step

Report every failure with its error class, operation, configurator key, configuration reference and cart
reference. A [health check](/docs/dg/dev/integrate-and-configure/integrate-health-checks.html) calls the cheapest read-only CPQ endpoint with the configured credentials. Failures, step
by step:

<div class="width-100">

| Step | Failure | Buyer sees | Recovery |
|---|---|---|---|
| Start (embedded) | Adapter unreachable | Back on the page with an error | Retry later |
| Selection (headless) | CPQ timeout | Error on the selection; state re-read before retry | Re-read state |
| Signed response | Bad checksum, expired timestamp, missing field | Error; nothing stored | Configure again |
| Cart write, with On-demand validation | CPQ unavailable | By default, line accepted unconfirmed, so the buyer keeps working; alternatively, line rejected. The business decides | Confirmed before the order |
| Cart write, with On-demand validation | Configuration invalid | By default, line kept and flagged for reconfiguration, so the buyer does not lose it; alternatively, line rejected. The business decides | Reconfigure |
| Order placement, with On-demand validation | Price changed | Order blocked, new price shown | Confirm and place again |
| Order placement, with On-demand validation and Configuration stock | Stock below the cart quantity | Order blocked, available quantity shown | Lower the quantity or reconfigure |
| Order placement, with On-demand validation | CPQ unavailable | By default, order refused with an error, which needs no build; placed unconfirmed only with [Orders placed during a CPQ outage](#orders-placed-during-a-cpq-outage) built. The business decides, based on the CPQ's availability agreement | Retry; or background revalidation, buyer notified of the outcome |
| Background revalidation | Price changed, stock missing or configuration invalid | By default, hold; alternatively, cancel or keep the price. The business decides, see [Orders placed during a CPQ outage](#orders-placed-during-a-cpq-outage) | Buyer notified |
| CPQ quote status | Status missed | Expired quote looks valid | Status checked at checkout |
| Order handoff | Bill of materials unavailable | Nothing; order placed | Asynchronous retry |

</div>

## Security

- **Shared signing key.** The adapter holds the same key and initialisation vector as Spryker. Set both per
  environment; the B2B Demo Marketplace defaults are for development.
- **Gateway request.** Authenticate the request to the adapter. By default, add a token through a request expander,
  because outbound IP addresses on PaaS can be shared or change. Restricting the adapter to calls from Spryker
  addresses is the alternative. The architect decides.
- **CPQ quote status.** The CPQ calls a Spryker Backend API resource. Authenticate the CPQ as an API client, see
  [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html).
- **Short validity.** A signed response older than 60 seconds is rejected.
- **Price tampering through the API.** [Glue](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-glue-api/install-the-product-configuration-glue-api.html)
  cart, wishlist and shopping-list items accept a configuration instance from any API client as posted, including
  completeness, prices and available quantity; Spryker only checks that the configurator key matches the product. So
  prices can be tampered with while the cart is built. When the buyer places the order, validate every configured line
  through On-demand validation. When the validation takes longer than the buyer can wait, show the buyer a message that
  the order is being confirmed, validate it in the background, and inform the buyer of the result by mail and by the
  order status in the order history, see [Orders placed during a CPQ outage](#orders-placed-during-a-cpq-outage).
  Without On-demand validation, the project sets prices and completeness server-side and cannot accept price changes
  through the API.
- **Credentials.** Headless CPQ credentials live in the environment of each Spryker application that calls the CPQ:
  Yves, the Storefront API, Zed or all three. They never reach the browser.
- **Personal data.** The gateway sends the customer reference. Send company and business unit when the CPQ
  prices by them; the customer reference stands in for names and addresses.

## Audit and observability

Log every CPQ call with operation, configurator key, configuration reference, cart reference, duration and error
class, and send a correlation ID the CPQ logs as well.

Price origin is visible on the line: a source price means a negotiated price, otherwise the instance price came from the
CPQ. The order keeps the configuration as placed. Model changes are recorded in the CPQ; the model version inside the
configuration ties a line to the model it was built on.

## Testing and alerting

Spryker recommends the following test approach and alerts. They let the team test without a live CPQ and see a CPQ
problem before buyers report it.

**Testing:**

- **CPQ sandbox:** ask the CPQ vendor for a sandbox per non-production environment, with the same models as production.
- **Mock adapter:** for the embedded pattern, the example configurator of the
  [Configurable Product feature](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html)
  stands in for the adapter, so the gateway round trip runs without the CPQ.
- **Mocked CPQ client:** functional tests of the project plugins replace the CPQ client with a mock that returns
  confirmed, changed, invalid and failed answers.
- **Contract tests:** check the requests and mappers of the CPQ client against the CPQ sandbox, one test per operation.
- **Failure tests:** cover every row of [Failure per step](#failure-per-step), including an expired signed response and
  an order placed during an outage.

**Alerts:**

- The CPQ health check fails.
- The rate of technical errors per operation rises.
- Call duration per operation approaches its timeout.
- Orders stay in `cpq needs validation` or `on hold` of [Orders placed during a CPQ outage](#orders-placed-during-a-cpq-outage) longer
  than the project allows.
- The bill of materials fetch moves an order to the error state.

## Extension points

Verified against the [B2B Demo Marketplace](https://github.com/spryker-shop/b2b-demo-marketplace) of Spryker release
202604.0.
Core: provided and wired by the
[Configurable Product feature](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html).
Project: built by the project on the named interface.

<div class="width-100">

| Piece | Purpose | Interface → stack | Core / project |
|---|---|---|---|
| Configurator | Configurator host and context per key | `ProductConfiguratorRequestExpanderPluginInterface` → Client `ProductConfigurationDependencyProvider::getProductConfigurationRequestExpanderPlugins()` | Project (the example plugin sets one host for all keys) |
| Configurator | Supported configurator keys per source | `getSupportedConfiguratorKeys()` in the Yves configs `ProductConfiguratorGatewayPageConfig`, `ProductConfigurationCartWidgetConfig`, `ProductConfigurationWishlistWidgetConfig`, `ProductConfigurationShoppingListWidgetConfig` | Project |
| Configurator | Round trip for product page, cart, wishlist, shopping list | `ProductConfiguratorRequestStrategyPluginInterface`, `ProductConfiguratorResponseStrategyPluginInterface` → Yves `ProductConfiguratorGatewayPageDependencyProvider` | Core |
| Configurator | Instance from session or default on add to cart | `ProductConfigurationCartChangeRequestExpanderPlugin` → Client `CartDependencyProvider::getAddItemsRequestExpanderPlugins()` | Core |
| Configurator | Line separation | `ProductConfigurationGroupKeyItemExpanderPlugin` → Zed `CartDependencyProvider::getExpanderPlugins()` | Core |
| Configurator, pricing | Validate, price and check stock on cart write, with On-demand validation | `CartPreCheckPluginInterface` → Zed `CartDependencyProvider::getCartPreCheckPlugins()`; `ItemExpanderPluginInterface` → `getExpanderPlugins()`, after the group key expander | Project |
| Configurator | Completeness at checkout | `ProductConfigurationCheckoutPreConditionPlugin` → Zed `CheckoutDependencyProvider::getCheckoutPreConditions()` | Core |
| Configurator, pricing | Validate, price and check stock before order, with On-demand validation | `CheckoutPreConditionPluginInterface` → `getCheckoutPreConditions()`; `CheckoutDataValidatorPluginInterface` → Zed `CheckoutRestApiDependencyProvider::getCheckoutDataValidatorPlugins()` | Project |
| Pricing | Price from the instance | `ProductConfigurationPriceProductExpanderPlugin` → Zed `PriceCartConnectorDependencyProvider::getPriceProductExpanderPlugins()`; `ProductConfigurationPriceProductFilterPlugin`, `ProductConfigurationVolumePriceProductFilterPlugin` → Service `PriceProductDependencyProvider::getPriceProductDecisionPlugins()` | Core |
| Pricing | Negotiated price over CPQ price | Item source price applied by `CartItemPricePlugin`; cleared on unlock by `SanitizeSourcePricesQuoteLockPreResetPlugin` → Zed `CartDependencyProvider::getQuoteLockPreResetPlugins()` | Core |
| Pricing | Exclude configured items from discounts | `DiscountableItemFilterPluginInterface` → Zed `DiscountDependencyProvider::getDiscountableItemFilterPlugins()` | Project |
| Pricing | Price breakdown in totals | `CalculationPluginInterface` → Zed `CalculationDependencyProvider::getQuoteCalculatorPluginStack()`, `::getOrderCalculatorPluginStack()` | Project |
| Quoting | Completeness at request for quote | `ProductConfigurationQuoteRequestQuoteCheckPlugin`, `ProductConfigurationQuoteRequestValidatorPlugin`, `ProductConfigurationQuoteRequestUserValidatorPlugin` → Client and Zed `QuoteRequestDependencyProvider` | Core |
| Quoting | Validate and price at request for quote, with On-demand validation | `QuoteRequestValidatorPluginInterface`, `QuoteRequestUserValidatorPluginInterface` → Zed `QuoteRequestDependencyProvider` | Project |
| Quoting | Block Spryker request for quote (CPQ quote) | `QuoteRequestPreCreateCheckPluginInterface` → Zed `QuoteRequestDependencyProvider::getQuoteRequestPreCreateCheckPlugins()` | Project |
| Quoting | Quote reference, status, validity on the cart | `QuoteExpanderPluginInterface` → Zed `QuoteDependencyProvider::getQuoteExpanderPlugins()` | Project |
| Quoting | Lock the accepted quote | `QuoteFacadeInterface::lockQuote()` | Core |
| Quoting | Quote reference on the order | `OrderExpanderPreSavePluginInterface` → Zed `SalesDependencyProvider::getOrderExpanderPreSavePlugins()` | Project |
| Quoting | Quote status from the CPQ | Backend API route provider → `GlueBackendApiApplicationDependencyProvider::getRouteProviderPlugins()` | Project |
| Quoting | Quote notifications | `MailTypeBuilderPluginInterface` → Zed `MailDependencyProvider::getMailTypeBuilderPlugins()` | Project |
| Configurator | Configuration on the order | `ProductConfigurationOrderItemsPostSavePlugin`, `ProductConfigurationOrderItemExpanderPlugin` → Zed `SalesDependencyProvider` | Core |
| Order handoff | Fetch the bill of materials, with Bill of materials, retried by a timeout event; export the order to the ERP | `CommandByOrderInterface` → Zed `OmsDependencyProvider::extendCommandPlugins()` | Project |
| Order handoff | Hold the order until every configured item has its bill of materials | `ConditionInterface` → Zed `OmsDependencyProvider::extendConditionPlugins()` | Project |
| Configurator, pricing | `CPQ Validate`: revalidate the order in the CPQ validation subprocess, with On-demand validation; pass without a result when the CPQ is offline. Notify the buyer of the outcome | `CommandByOrderInterface` → Zed `OmsDependencyProvider::extendCommandPlugins()` | Project |
| Configurator, pricing | `Is order valid?`, `Is stuck longer than allowed?`: route the order through the CPQ validation subprocess to handoff, on hold or cancelled | `ConditionInterface` → Zed `OmsDependencyProvider::extendConditionPlugins()` | Project |
| Configurator, pricing | Growing interval between checks of an order in `on hold`, optional | `TimeoutProcessorPluginInterface` → Zed `OmsDependencyProvider::getTimeoutProcessorPlugins()` | Project |
| Configurator | Configuration in Back Office and storefront order views | `ProductConfigurationSalesOrderDetailDataExpanderPlugin`; order item display widget | Core, display per key project |
| Configurator | Reorder restores configuration | `ProductConfigurationCartReorderItemHydratorPlugin` → Zed `CartReorderDependencyProvider::getCartReorderItemHydratorPlugins()` | Core |
| Configurator | Revalidate on reorder, with On-demand validation | `CartReorderValidatorPluginInterface` → `getCartReorderValidatorPlugins()`, or the cart-write check | Project |
| Configurator, pricing | Verify and price on reorder and amendment, with On-demand validation | `CartReorderItemHydratorPluginInterface` → Zed `CartReorderDependencyProvider::getCartReorderItemHydratorPlugins()`, after `ProductConfigurationCartReorderItemHydratorPlugin` | Project |
| Pricing | Amendment price strategy per configuration | `OriginalSalesOrderItemPriceGroupKeyExpanderPluginInterface` → Service `PriceProductSalesOrderAmendmentDependencyProvider::getOriginalSalesOrderItemPriceGroupKeyExpanderPlugins()` | Project |
| Configurator | Glue cart items with configuration | `CartItemProductConfigurationRestRequestValidatorPlugin`, `ProductConfigurationCartItemExpanderPlugin`, `ProductConfigurationCartItemMapperPlugin`, `ProductConfigurationRestCartItemsAttributesMapperPlugin` | Core |
| Configurator | Headless configuration entry points | Yves `RouteProviderPluginInterface` → `RouterDependencyProvider::getRouteProvider()`; storefront resources on [API Platform](/docs/integrations/spryker-api/api-platform/api-platform.html) | Project |
| All | Health check | `HealthCheckPluginInterface` → Zed `HealthCheckDependencyProvider::getHealthCheckPlugins()` | Project |

</div>
