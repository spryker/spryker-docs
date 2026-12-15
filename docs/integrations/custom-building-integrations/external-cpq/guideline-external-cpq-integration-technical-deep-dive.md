---
title: "Integrating an external CPQ with Spryker: technical deep dive"
description: Technical detail of a CPQ integration with Spryker - behavior per step, data contracts, pricing, quoting, revalidation, failure handling, security, build steps and extension points.
last_updated: Dec 11, 2026
template: concept-topic-template
---

This document holds the technical detail behind the
[architecture guideline](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html):
what Spryker does per step, the contracts, and the extension point for each piece the project builds. The guideline
holds the choice of pattern and its defaults. Capability names, such as On-demand validation and Configuration stock,
are defined in
[What to establish about the CPQ](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#what-to-establish-about-the-cpq).

## Behavior per step

The table shows what Spryker does per step in the two configurator patterns. With
[Embedded](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#embedded),
the buyer configures in the CPQ's own UI. With
[Headless](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#headless),
the project builds the configuration UI on the CPQ API. The Embedded and Headless columns hold only the differences;
"No difference" means the step works the same in both patterns.

<div class="width-100">

| Step | Both patterns | Embedded | Headless |
|---|---|---|---|
| Product page | Shows the catalog price and the display data of the default configuration, or of the buyer's configured product after the buyer configures | Configure button posts to the gateway | A project route or resource opens the project UI |
| Start configuration | Context: customer reference, store, locale, currency, price mode; the project adds company and business unit | Server-to-server request for a redirect URL, then redirect | Start call per product |
| Finish configuration | The configured product carries the configurator key, configuration, display data, completeness, prices and available quantity | Signed post back; Spryker checks the checksum, the timestamp and the mandatory fields, then keeps the configured product in the session for the product page, or writes it into the cart, shopping-list or wishlist item | Commit and price call; the project builds the configured product from the result |
| Add to cart | The hash of the configured product separates lines; the price comes from the configured product | Configured product taken from the session | Project code adds the configured product through the Cart client, `CartClientInterface::addItems()` |
| Change a configured product | The new configured product replaces the old one; the quantity is lowered to the available quantity | Reconfigure through the gateway | Project UI restores the start state |
| Shopping list and wishlist | The configured product is stored with the item and is not refreshed when the list opens; with On-demand validation, the revalidation before the order checks the price again | Reconfigure through the gateway | Project UI |
| Request for quote | Spryker implementation by default rejects incomplete configurations at creation and at each update; the agent changes price and quantity | No difference | No difference |
| Checkout | Spryker implementation by default blocks incomplete lines; with On-demand validation, the project revalidates before the order | No difference | No difference |
| Order | The order item keeps the configurator key, configuration and display data | No difference | No difference |
| Reorder and amendment | The configuration is restored as incomplete and without a configuration price | Reconfigure through the gateway | Project UI |

</div>

## The item with a configured product

A configured product is the result of a configuration in the CPQ. A cart item, a shopping list item, a wishlist item or an
order item can carry a configured product.

- **Product:** the concrete product that carries the configurator key in the product configuration data.
- **Configuration:** Spryker itself never changes it and returns it as stored, on the cart, the shopping list, the wishlist and the order. With Stored
  configurations, it holds the CPQ's identifier; otherwise, the full document. Keep it small: every cart load reads it.
- **Display data:** what the storefront and the Back Office render. The project builds the rendering per configurator
  key.
- **Line identity:** the group key gets the hash of the configured product, so two configurations of one product stay two lines.
  When the CPQ price does not depend on some data of the configured product, for example the quantity, exclude that data from the hash
  through the Service `ProductConfigurationConfig::getConfigurationFieldsNotAllowedForEncoding()`. A change of that data then keeps
  the line and its price, and Spryker does not call the CPQ again. The B2B Demo Marketplace excludes the quantity.
- **Price:** the configured product holds prices per currency and price mode, with optional volume prices. Price decision
  plugins pick the price for the current currency and price mode. A source price on the item overrides it.
- **Stock:** the configured product holds the available quantity. The storefront uses it for the product page, the shopping list
  and when a line is replaced. The cart counts the quantity per configuration against the Spryker availability of the
  concrete product. With Configuration stock, mark the product as never out of stock in the product stock data, and
  check the quantity with the CPQ in the revalidation.

## Data contracts

The
[configuration process flow](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html)
names the gateway fields, and
[Create a product configurator](/docs/pbc/all/product-information-management/latest/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html)
shows an adapter built against them.

**Gateway request** (Spryker → adapter, server-to-server JSON): configurator key, customer reference, store, locale,
price mode, currency, product SKU, item group key, current configuration and display data, quantity, wishlist or
shopping-list item identifier, source type, back URL and submit URL. The answer carries a success flag, the redirect URL and a
message.

**Gateway response** (configurator → Spryker, browser form post): configured product, SKU, item group key,
customer reference, source type, wishlist or shopping-list item identifier, timestamp and checksum. Source type, checksum,
timestamp and configurator key are mandatory. The checksum is a CRC32 of the posted data, encrypted with a key and an
initialization vector that Spryker and the adapter share. The
[checksum section](/docs/pbc/all/product-information-management/latest/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html#configuratorpage)
shows the generator that the adapter calls.

**Prices in the configured product:** per currency, a gross and a net amount for the default price type, plus optional price
data that carries volume prices.

**Identifier mapping:** the product configuration data import sets the configurator key and the default configuration
per concrete product. The default configuration carries the CPQ model identifier, so the adapter or the CPQ client
maps the SKU to the model.

**CPQ client.** Every server-side call goes through one project client, built on the
[ERP integration template](/docs/integrations/custom-building-integrations/erp-integration-template.html). Despite its
name, the template is a generic Spryker Client for third-party calls: it provides the request builder, logging and
failed-response handling. Yves and the Storefront API call the client directly; Zed plugins get it through the module's
dependency provider. The operations are:

- Configuration API: start, set value, state, commit, price
- On-demand validation: validate and price all configured products of a cart in one call
- Stored configurations: restore, called by the Headless configuration routes or resources when the buyer changes a
  configured product; with Embedded, the adapter restores on the CPQ side
- Quote API: create, read, accept

The client separates two error classes. **Business errors** (invalid selection, conflict, incomplete, price
unavailable) reach the buyer. **Technical errors** (timeout, unavailable, authentication) stop the operation.

## Pricing

**The configured product is the price cache.** When the CPQ returns a price validity, the adapter adds it to the
configuration before it signs the result, and the revalidation writes it into the configured product it replaces. While the price
is valid, the revalidation skips the call. A client can post any validity with a configured product through the
Storefront API, so use the price validity only when the project rejects such items; see [Security](#security).

**A currency change needs no CPQ call** when the configured product holds a price for the new currency. A change of company or
business unit does not reprice the line: the next revalidation does, with On-demand validation.

**[Spryker discounts](/docs/pbc/all/discount-management/latest/base-shop/promotions-discounts-feature-overview.html)
apply to items with a configured product by default.** To exclude them, when the CPQ already applies contract prices, add a
discountable item filter.

**A price breakdown from the CPQ** that the cart or the order must show goes into a calculation plugin and is stored
on the order item.

## Quoting

**[Spryker request for quote](/docs/pbc/all/request-for-quote/latest/request-for-quote.html).** The request is created
from a cart, and each version stores a copy of the cart. Spryker implementation by default rejects incomplete configurations
at creation and at each update, by the buyer and by the agent. An agent changes the price and the quantity; a configuration change goes back to the buyer's
cart. Acceptance turns the version into a locked cart that keeps the source prices.

**CPQ quote.** Spryker ships none of the CPQ quote path. The project builds these pieces:

1. **Block Spryker request for quote** for carts with a configured product: a Client quote check for the buyer, and
   Zed validators for the server side and for the agent.
2. **Quote operations:** project routes or storefront resources let the buyer request and read CPQ quotes, including
   quotes that a sales representative releases in the CPQ.
3. **Acceptance:** the project reads the quote, creates or fills a cart with the quoted lines and their source prices,
   stores the quote reference, status and validity on the cart, and locks it.
4. **Status:** by default, checkout reads the status from the CPQ, so no inbound API is needed. When the storefront
   must show status changes as they happen, the CPQ pushes them to a
   [Backend API](/docs/integrations/spryker-api/backend-api/backend-api.html) resource.
5. **Checkout guard:** a checkout pre-condition rejects an expired, withdrawn or unapproved quote.
6. **Quote reference on the order.**
7. **Notifications and documents:** quote mails, and proposal documents that the CPQ produces, linked or streamed
   through project routes.

## Revalidation and outage

**Default, with On-demand validation: one revalidation before order placement.** A checkout pre-condition sends all configured products of the cart to
the CPQ in one call. The pre-condition runs for orders from the storefront and from the Storefront API. For the
Storefront API, a checkout data validator can run the same check earlier and return it as a validation error. The
pre-condition can then reuse its answer; otherwise, the order makes two CPQ calls. Order amendment runs separate plugin stacks, so
register the plugins in the amendment stacks too; see [Extension points](#extension-points). When
the CPQ reports a changed price, missing stock or an invalid configuration, the check blocks the order and returns the
new value or a message to reconfigure. A checkout pre-condition does not save the cart, so the new price enters the
cart in one of two ways: the buyer configures the line again, or the cart reload runs the item expander of the cart
write point and writes it.

**Optional points**, each with its own plugin: cart write, request-for-quote creation, and reorder or amendment. At
cart write, the pre-check runs before Spryker expands the items: it sends the configured products of the change to the
CPQ in one call and rejects an invalid line. An item expander after the group key expander reuses that answer and
writes the CPQ price into the configured product of the final line.

**When the CPQ is down at order placement**, the default check refuses the order with a technical error the buyer can
retry. This needs no extra build.

**Without On-demand validation**, nothing checks the price again: the price of the configured product stands at order
placement, also for a line from a shopping list or a saved cart.

### Orders placed during a CPQ outage

This alternative scenario keeps taking orders while the CPQ is down and confirms them later. It requires On-demand validation,
and it adds states, commands, conditions and a mail to the order's
[state machine](/docs/pbc/all/order-management-system/latest/base-shop/state-machine-cookbook/state-machine-cookbook-state-machine-fundamentals.html).
At order placement, the check accepts the order unconfirmed instead of refusing it. Every order then passes a CPQ
validation subprocess before the order handoff:

1. On enter of `new`, the order moves to `cpq start`.
2. `Is order valid?` sends a confirmed order to `handoff`, and any other order to `cpq needs validation`.
3. `CPQ Validate` revalidates the order, and the order moves to `cpq validated`.
4. `Is order valid?` sends a confirmed order to `handoff`, and any other order to `on hold`.
5. From `on hold`, a timeout runs `Is stuck longer than allowed?`: a stuck order moves to `cancelled`, and any other
   order returns to `cpq needs validation`.
6. A project command on the transition from `cpq validated` to `handoff` and on the transition to `cancelled` mails
   the outcome to the buyer. The order history shows the same status.

Each timeout revalidates an order on hold. An order that stays invalid past the limit is cancelled, and the buyer
orders again. The transition to `cancelled` also runs the cancel or refund command of the project's payment process,
as for any other cancelled order. An outage longer than the limit cancels every order placed during it, so set the
limit from the longest CPQ outage the business accepts.

{% comment %}
The SVG is hosted on S3. After editing the Mermaid source in the details block below the image,
update the handwritten SVG to match it, then re-upload it under the same file name.
{% endcomment %}
![CPQ validation subprocess of the order state machine: on enter of new, the order moves to cpq start; a valid order moves to handoff, any other order to cpq needs validation; on enter, the command CPQ Validate moves it to cpq validated; a valid order moves to handoff, any other order to on hold; from on hold, a timeout checks whether the order is stuck longer than allowed: a stuck order is cancelled, any other order returns to cpq needs validation](https://spryker.s3.eu-central-1.amazonaws.com/docs/integrations/external-cpq/cpq-outage-order-states.svg)

<details>
<summary>Diagram Order state machine: CPQ validation subprocess source (Mermaid)</summary>

```mermaid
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
```

</details>

The project builds and configures these pieces:

- **`Is order valid?` (condition):** true when the last validation of the order succeeded.
- **`CPQ Validate` (command):** revalidates all order items with a configured product and stores the result. When the CPQ is
  down, it does not fail, so the order always moves on to `cpq validated`. Log the failure for the Back Office team.
- **`Is stuck longer than allowed?` (condition):** true when the order has spent longer than the project's limit in the
  subprocess, for example 30 minutes, or when the last validation returned a business error, for example a changed
  price. A business error does not change with another call, so the order is cancelled at the next timeout and the
  mail tells the buyer to order again.
- **Timeout from `on hold`:** sets how often the order is checked again, for example `timeout="5 minute"` on the
  transition. For a growing interval, for example 1, 2, 4, 8 and 16 minutes, use a timeout processor plugin.

## After the order

**The order item keeps the configurator key, the configuration and the display data.** The order item price is the
price the buyer paid. Cancellation and returns work per order item, and returns show the configuration.

**The order handoff passes the configuration on.** A state machine command exports the order to the system that
fulfills it, usually the ERP: with Stored configurations, the reference; otherwise, the full document. The
[ERP integration template](/docs/integrations/custom-building-integrations/erp-integration-template.html) ships an
export command as a starting point. The bill of materials goes from the CPQ to the system that manufactures, outside
Spryker.

**[Reorder](/docs/pbc/all/customer-relationship-management/latest/base-shop/reorder-feature-overview.html) and
[order amendment](/docs/pbc/all/order-management-system/latest/base-shop/order-amendment-feature-overview.html)**
restore each configuration as incomplete and without a configuration price, so the buyer configures again. With
On-demand validation, a project hydrator after the registered hydrator confirms and prices the configuration, so the line
stays orderable. For amendment, the project can keep the original price per order item with a configured product instead. To change a
configuration after the order, cancel the item and order it again.

## Calls and failures

Revalidation sends all configured products of a cart in one call. Set timeouts per operation: short for configuration
steps, longer for validation, longest for quotes and documents. Retry read calls only.

<div class="width-100">

| Step | Embedded | Headless |
|---|---|---|
| Start | One server-to-server call, then a redirect | One call |
| Each selection | No calls, inside the configurator | One call |
| Finish | No calls, browser post | One commit call and one price call |
| Order placement, by default | One call per cart | One call per cart |
| Each optional revalidation point | One call per cart | One call per cart |

</div>

Report every failure with its error class, operation, configurator key, configuration reference and cart reference.

<div class="width-100">

| Step | Failure | Buyer sees | Recovery |
|---|---|---|---|
| Start, embedded | Adapter unreachable | Back on the page with an error | Retry later |
| Selection, headless | CPQ timeout | Error on the selection | Read the state again, then retry |
| Signed response | Bad checksum, expired timestamp or missing field | Error; nothing stored | Configure again |
| Optional cart write check | CPQ unavailable | By default, line accepted without a CPQ check; rejecting it is the alternative | Checked again before the order |
| Order placement | Price changed or stock below the cart quantity | Order blocked, new value shown | Take the new price into the cart (see [Revalidation and outage](#revalidation-and-outage)) and place again, or lower the quantity |
| Order placement | Configuration invalid | Order blocked | Reconfigure |
| Order placement | CPQ unavailable | Order refused with an error; with the alternative outage scenario, order placed unconfirmed | Retry; with that scenario, background revalidation and a mail |
| CPQ quote status | Status change missed | Nothing until checkout | Checkout reads the status again |
| Checkout of a quoted cart | CPQ unavailable when the quote guard reads the status | Order refused with an error | Retry |
| Order handoff | Export fails | Nothing; the order is placed | A state machine timeout retries; after the last attempt, the order moves to an error state and an alert fires; the Back Office team resends it with a manual state machine event |

</div>

## Security

- **Signing key.** The adapter holds the same key and initialization vector as Spryker. Set both per environment; the
  B2B Demo Marketplace values are for development only. Spryker rejects a signed response older than 60 seconds
  (Client `ProductConfigurationConfig::getProductConfiguratorResponseMaxValidSeconds()`).
- **Gateway request.** Authenticate the request to the adapter. By default, add a token through a request expander,
  because outbound IP addresses on Spryker PaaS can be shared or change.
- **Posted configured products.** The
  [Storefront API](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-glue-api/install-the-product-configuration-glue-api.html)
  accepts the configured product on cart, wishlist and shopping-list items as posted, including completeness, prices and
  available quantity. For a new cart item, Spryker checks only that the configurator key matches the product. For
  shopping-list and wishlist items, Spryker checks only that the product has a configuration. The revalidation before the
  order catches a changed price, unless a posted price validity makes it skip the call; see [Pricing](#pricing). Without On-demand validation, the project rejects items with a configured product posted through the
  Storefront API in a REST request validator on the cart-item, wishlist-item and shopping-list-item resources. A cart
  pre-check cannot tell where an item comes from, so it would also block the gateway and the project's own Headless
  resources.
- **Inbound calls.** The CPQ calls a Spryker Backend API resource as an authenticated API client; see
  [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html).
- **Credentials.** CPQ credentials live in the environment of each Spryker application that calls the CPQ, and never
  reach the browser.
- **Personal data.** Send the customer reference, and company and business unit when the CPQ prices by them. Do not
  send names or addresses.

## Observability and testing

Log every CPQ call with the operation, configurator key, configuration reference, cart reference, duration and error
class, and send a correlation ID that the CPQ logs as well. A
[health check](/docs/dg/dev/integrate-and-configure/integrate-health-checks.html) calls the cheapest read-only CPQ
endpoint with the configured credentials.

Alert when:

- The CPQ health check fails.
- The rate of technical errors per operation rises.
- The call duration per operation approaches its timeout.
- Orders stay in the CPQ validation subprocess longer than the project allows.

Test without a live CPQ:

- **Mock configurator:** for embedded, the example configurator of the B2B Demo Marketplace runs the gateway round
  trip.
- **Mocked CPQ client:** functional tests of the project plugins replace the client with a mock that returns
  confirmed, changed, invalid and failed answers.
- **Contract tests:** one test per operation checks the requests and mappers against a CPQ sandbox with the
  production models.

## Build steps

Each step is a story; [Extension points](#extension-points) names its interface. Build the default path first:

1. CPQ client with its operations and error classes.
2. Embedded: configurator host and context per configurator key, supported keys, the gateway request token, and the
   signing key and initialization vector per environment. When the CPQ vendor or a partner offers no adapter, the
   project builds and runs it as a separate story: it implements the gateway request and response in
   [Data contracts](#data-contracts). The
   [Embedded](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html#embedded)
   pattern names who runs it and where.
3. Headless, instead of step 2: configuration routes or storefront resources, and the configuration UI. Split this
   step per screen of the UI.
4. Display of the configuration per configurator key in cart, shopping list, wishlist, order and Back Office, one
   story per channel. With wishlists, install and wire the wishlist packages first; see
   [Extension points](#extension-points).
5. Product data: configurator key and default configuration per product, and never out of stock with Configuration
   stock.
6. With On-demand validation: revalidation before order placement, in the checkout pre-condition stacks for orders and
   for order amendments; optionally, an earlier check in the Storefront API. Without
   it: the rejection of items with a configured product posted through the Storefront API.
7. Order export with the configuration, retried by a timeout, with an error state after the last attempt.
8. Health check, logging and alerts.

Add an alternative scenario when the project needs it:

9. Revalidation at cart write, at request for quote, and at reorder and amendment, one story per point.
10. Exclusion of items with a configured product from discounts.
11. Price validity: the adapter adds it to the configuration before signing, and the revalidation plugins skip the
    call while it holds. Add the rejection of items with a configured product posted through the Storefront API
    from step 6.
12. Price breakdown in totals.
13. Original price per order item with a configured product on amendment.
14. CPQ quote: one story per piece in [Quoting](#quoting).
15. Orders placed during a CPQ outage: one story for the state machine, and one per command, condition and timeout
    processor in [Orders placed during a CPQ outage](#orders-placed-during-a-cpq-outage).

## Extension points

Applies from Spryker release 202604.0. Verified against the B2B Demo Marketplace, and the wishlist pieces against
their packages. **Spryker Core** pieces ship with and are wired by the
[Configurable Product feature](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html).
**Project** pieces are built by the project on the named interface.

The wishlist pieces are an exception to Spryker Core: they come with the
[`spryker/product-configuration-wishlist`](https://github.com/spryker/product-configuration-wishlist),
[`spryker-shop/product-configuration-wishlist-widget`](https://github.com/spryker-shop/product-configuration-wishlist-widget)
and
[`spryker/product-configuration-wishlists-rest-api`](https://github.com/spryker/product-configuration-wishlists-rest-api)
packages. The [B2B Demo Marketplace](https://github.com/spryker-shop/b2b-demo-marketplace) does not install them, so a
project that needs wishlists adds and wires them.

<div class="width-100">

| Need | Interface → stack | Spryker Core / project |
|---|---|---|
| CPQ client | Project Client module, copied from the [ERP integration template](/docs/integrations/custom-building-integrations/erp-integration-template.html); no Composer dependency, so the project owns the code | Project |
| Product configuration data import | `ProductConfigurationDataImportPlugin` → Zed `DataImportDependencyProvider` | Spryker Core |
| Configurator host, context and gateway request token per key | `ProductConfiguratorRequestExpanderPluginInterface` → Client `ProductConfigurationDependencyProvider::getProductConfigurationRequestExpanderPlugins()` | Project; the example plugin sets one host for all keys |
| Supported configurator keys per source | `getSupportedConfiguratorKeys()` in the Yves configs `ProductConfiguratorGatewayPageConfig`, `ProductConfigurationCartWidgetConfig`, `ProductConfigurationShoppingListWidgetConfig`, `ProductConfigurationWishlistWidgetConfig` | Project |
| Gateway round trip for product page, cart, shopping list and wishlist | `ProductConfiguratorRequestStrategyPluginInterface`, `ProductConfiguratorResponseStrategyPluginInterface` → Yves `ProductConfiguratorGatewayPageDependencyProvider` | Spryker Core |
| Configured product from the session on add to cart | `ProductConfigurationCartChangeRequestExpanderPlugin` → Client `CartDependencyProvider::getAddItemsRequestExpanderPlugins()` | Spryker Core |
| Line separation | `ProductConfigurationGroupKeyItemExpanderPlugin` → Zed `CartDependencyProvider::getExpanderPlugins()` | Spryker Core |
| Quantity per configuration in the availability check and for volume prices | `ProductConfigurationCartItemQuantityCounterStrategyPlugin` → Zed `AvailabilityDependencyProvider`, `AvailabilityCartConnectorDependencyProvider`, `PriceCartConnectorDependencyProvider` | Spryker Core |
| Price from the configured product | `ProductConfigurationPriceProductExpanderPlugin` → Zed `PriceCartConnectorDependencyProvider::getPriceProductExpanderPlugins()`; `ProductConfigurationPriceProductFilterPlugin`, `ProductConfigurationVolumePriceProductFilterPlugin` → Service `PriceProductDependencyProvider::getPriceProductDecisionPlugins()` | Spryker Core |
| Negotiated price over the configuration price | Item source price applied by `CartItemPricePlugin`; cleared on unlock by `SanitizeSourcePricesQuoteLockPreResetPlugin` → Zed `CartDependencyProvider::getQuoteLockPreResetPlugins()` | Spryker Core |
| Completeness at checkout | `ProductConfigurationCheckoutPreConditionPlugin` → Zed `CheckoutDependencyProvider::getCheckoutPreConditions()`, `::getCheckoutPreConditionsForOrderAmendment()` | Spryker Core |
| Revalidation before order placement | `CheckoutPreConditionPluginInterface` → Zed `CheckoutDependencyProvider::getCheckoutPreConditions()`, and for amendment `::getCheckoutPreConditionsForOrderAmendment()` and `::getCheckoutPreConditionsForOrderAmendmentAsync()`; optional `CheckoutDataValidatorPluginInterface` → Zed `CheckoutRestApiDependencyProvider::getCheckoutDataValidatorPlugins()`, `::getCheckoutDataValidatorPluginsForOrderAmendment()` | Project |
| Revalidation at cart write, optional | `CartPreCheckPluginInterface` → Zed `CartDependencyProvider::getCartPreCheckPlugins()`, rejects an invalid line; `ItemExpanderPluginInterface` → `getExpanderPlugins()`, after the group key expander, writes the CPQ price; for amendment, also the `ForOrderAmendment` and `ForOrderAmendmentAsync` variants of both methods | Project |
| Completeness at request for quote | `ProductConfigurationQuoteRequestQuoteCheckPlugin`, `ProductConfigurationQuoteRequestValidatorPlugin`, `ProductConfigurationQuoteRequestUserValidatorPlugin` → Client and Zed `QuoteRequestDependencyProvider` | Spryker Core |
| Revalidation at request for quote, optional | `QuoteRequestValidatorPluginInterface`, `QuoteRequestUserValidatorPluginInterface` → Zed `QuoteRequestDependencyProvider` | Project |
| Exclude items with a configured product from discounts | `DiscountableItemFilterPluginInterface` → Zed `DiscountDependencyProvider::getDiscountableItemFilterPlugins()` | Project |
| Price breakdown in totals | `CalculationPluginInterface` → Zed `CalculationDependencyProvider::getQuoteCalculatorPluginStack()`, `::getOrderCalculatorPluginStack()` | Project |
| Block Spryker request for quote (CPQ quote) | Buyer: `QuoteRequestQuoteCheckPluginInterface` → Client `QuoteRequestDependencyProvider::getQuoteRequestQuoteCheckPlugins()`, which also hides the request-for-quote button; server side: `QuoteRequestValidatorPluginInterface`, and for the agent `QuoteRequestUserValidatorPluginInterface` → Zed `QuoteRequestDependencyProvider` | Project |
| Cart from an accepted CPQ quote | `QuoteFacadeInterface::lockQuote()`, which only sets the flag, then `PersistentCartFacadeInterface::createQuote()`; the flag is saved when `QuoteTransfer::IS_LOCKED` is in `QuoteConfig::getQuoteFieldsAllowedForSaving()`, as in the B2B Demo Marketplace | Spryker Core, called by project code |
| Quote reference, status and validity on the cart | `QuoteExpanderPluginInterface` → Zed `QuoteDependencyProvider::getQuoteExpanderPlugins()` | Project |
| Quote guard at checkout | `CheckoutPreConditionPluginInterface` → Zed `CheckoutDependencyProvider::getCheckoutPreConditions()`, and the order amendment stacks as for the revalidation | Project |
| Quote reference on the order | `OrderExpanderPreSavePluginInterface` → Zed `SalesDependencyProvider::getOrderExpanderPreSavePlugins()` | Project |
| Quote status pushed by the CPQ | Backend API route provider → `GlueBackendApiApplicationDependencyProvider::getRouteProviderPlugins()` | Project |
| Quote notifications | `MailTypeBuilderPluginInterface` → Zed `MailDependencyProvider::getMailTypeBuilderPlugins()` | Project |
| Configuration on the order | `ProductConfigurationOrderItemsPostSavePlugin`, `ProductConfigurationOrderItemExpanderPlugin` → Zed `SalesDependencyProvider` | Spryker Core |
| Configuration in Back Office and storefront order views | `ProductConfigurationSalesOrderDetailDataExpanderPlugin`; Yves `ProductConfigurationOrderItemDisplayWidget` | Spryker Core |
| Display per configurator key | `ProductConfigurationRenderStrategyPluginInterface` (product page), `CartProductConfigurationRenderStrategyPluginInterface`, `ShoppingListItemProductConfigurationRenderStrategyPluginInterface`, `WishlistItemProductConfigurationRenderStrategyPluginInterface`, `SalesProductConfigurationRenderStrategyPluginInterface` → the matching Yves widget dependency providers; Back Office: Zed `ProductConfigurationRenderStrategyPluginInterface` from `SalesProductConfigurationGuiExtension` → `SalesProductConfigurationGuiDependencyProvider` | Project |
| Headless: add the configured product built from the commit | Client `CartClientInterface::addItems()`, with the configured product on the item | Spryker Core, called by project code |
| Reject items with a configured product posted through the Storefront API, without On-demand validation or with price validity | `RestRequestValidatorPluginInterface` → Glue `GlueApplicationDependencyProvider::getRestRequestValidatorPlugins()` | Project |
| Order export | `CommandByOrderInterface` → Zed `OmsDependencyProvider::extendCommandPlugins()`; the attempt limit as a `ConditionInterface` → `extendConditionPlugins()` | Project |
| Alternative outage scenario: `CPQ Validate` and the buyer mail | `CommandByOrderInterface` → Zed `OmsDependencyProvider::extendCommandPlugins()` | Project |
| Alternative outage scenario: `Is order valid?`, `Is stuck longer than allowed?` | `ConditionInterface` → Zed `OmsDependencyProvider::extendConditionPlugins()` | Project |
| Alternative outage scenario: growing interval in `on hold` | `TimeoutProcessorPluginInterface` → Zed `OmsDependencyProvider::getTimeoutProcessorPlugins()` | Project |
| Reorder restores the configuration | `ProductConfigurationCartReorderItemHydratorPlugin` → Zed `CartReorderDependencyProvider::getCartReorderItemHydratorPlugins()` | Spryker Core |
| Confirm and price on reorder and amendment, optional | `CartReorderItemHydratorPluginInterface` → Zed `CartReorderDependencyProvider::getCartReorderItemHydratorPlugins()`, after the Spryker Core hydrator | Project |
| Original price per order item with a configured product on amendment | `OriginalSalesOrderItemPriceGroupKeyExpanderPluginInterface` → Service `PriceProductSalesOrderAmendmentDependencyProvider::getOriginalSalesOrderItemPriceGroupKeyExpanderPlugins()` | Project |
| Storefront API cart items with a configuration | `CartItemProductConfigurationRestRequestValidatorPlugin`, `ProductConfigurationCartItemExpanderPlugin`, `ProductConfigurationCartItemMapperPlugin`, `ProductConfigurationRestCartItemsAttributesMapperPlugin` | Spryker Core |
| Headless configuration, CPQ quote and proposal document entry points | Yves `RouteProviderPluginInterface` → `RouterDependencyProvider::getRouteProvider()`; storefront resources on [API Platform](/docs/integrations/spryker-api/api-platform/api-platform.html) | Project |
| Health check | `HealthCheckPluginInterface` → Zed `HealthCheckDependencyProvider::getHealthCheckPlugins()` | Project |

</div>
