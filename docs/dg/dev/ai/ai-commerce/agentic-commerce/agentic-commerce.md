---
title: Agentic Commerce
description: Learn how the Agentic Commerce feature lets an AI assistant act for a buyer in a Spryker shop, with OAuth consent, scopes, MCP tools, and a cart hand-off link.
last_updated: Dec 22, 2026
template: concept-topic-template
label: early-access
keywords: ai, agentic commerce, mcp, model context protocol, oauth, delegated access, consent, scopes, cart hand-off, agent
related:
  - title: Use and test the Agentic Commerce feature
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/use-and-test-agentic-commerce.html
  - title: Install the Agentic Commerce feature
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html
  - title: Extend and configure Agentic Commerce
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/extend-agentic-commerce.html
  - title: Storefront MCP server
    link: docs/dg/dev/ai/ai-commerce/storefront-mcp-server/storefront-mcp-server.html
  - title: Install the Storefront MCP server
    link: docs/dg/dev/ai/ai-commerce/storefront-mcp-server/install-storefront-mcp-server.html
---

The Agentic Commerce feature lets an AI assistant work in your shop for a buyer. The buyer connects the assistant to the shop and gives it limited access. The assistant can then look up products and prices, read the buyer's carts, add products to a cart or remove them, and give the buyer a link that opens a cart in the shop. The buyer always keeps control. The buyer decides what the assistant may do, can stop the access at any time, and finishes the purchase in the shop.

{% info_block warningBox "Early access" %}

This is an early-access preview. The interface, the configuration, and the package versions can change before the general release.

{% endinfo_block %}

The feature is the `AgenticCommerce` module of the `spryker-feature/agentic-commerce` package. It runs on top of the [Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/storefront-mcp-server.html) of Glue Storefront. To install it, see [Install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html). To try it as a buyer, see [Use and test the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/use-and-test-agentic-commerce.html). To add your own tools, configure the limits of the tools, or use the plugin extension points, see [Extend and configure Agentic Commerce](/docs/dg/dev/ai/ai-commerce/agentic-commerce/extend-agentic-commerce.html).

## What the assistant can do

With the current release, a buyer can ask the assistant questions about price and availability. The assistant answers with the prices and the availability that apply to this buyer. The buyer can ask the assistant to put products into a cart. Then the buyer can ask the assistant for a link that opens the cart in the shop. The buyer opens the link, checks the cart, and orders in the shop as usual.

The assistant never places an order for the buyer in this release.

## Actors

<div class="width-100">

| ACTOR | DESCRIPTION |
| --- | --- |
| Buyer | A customer of the shop. A buyer can also be a company user of a company. The buyer connects an AI assistant to the shop and decides what it may do. |
| Principal | The account that the assistant acts for. It is the customer or one of the company users of the customer. The assistant sees only what this account sees. |
| AI client | The app of the assistant, for example an MCP client. It is the OAuth client. It must register in the shop, or use a Client ID Metadata Document, before a buyer can connect it. |
| Shop | The Yves storefront shows the consent page. Glue Storefront serves the OAuth endpoints and the MCP endpoint `/mcp`. Zed keeps the clients, the consents, and the hand-off links. |

</div>

## How a buyer connects an assistant

The feature uses the OAuth 2.0 authorization code flow with PKCE (Proof Key for Code Exchange). PKCE binds the authorization code to the client that asked for it. Before step 2, the client creates a random secret, the code verifier, of 43 to 128 characters from `A-Z`, `a-z`, `0-9`, `-`, `.`, `_`, and `~`. With the authorization request, the client sends only the code challenge: the SHA-256 hash of the verifier, encoded as base64url without padding, and `code_challenge_method=S256`. In step 6, the client sends the verifier with the code. The shop hashes the verifier and compares it with the challenge, so a stolen code is useless without the verifier.

The shop accepts only the `S256` method. With the `plain` method, the challenge is the verifier itself, so anyone who sees the authorization request could redeem the code. The shop answers an authorization request with another method, or without a valid challenge, with `invalid_request`, and its metadata lists `S256` as the only value of `code_challenge_methods_supported`.

The steps are as follows:

1. The AI client calls `/mcp` without a token. The shop answers with `401` and the address of its metadata. The client reads the metadata documents of the shop and registers itself, or uses the URL of its Client ID Metadata Document as its client ID.
2. The client opens the authorization page of the shop in the browser of the buyer.
3. The buyer signs in to the shop. The shop asks for a recent password sign-in, so a long-lasting session cannot approve a connection.
4. The shop shows the consent page. The page shows the name of the client and how much the shop trusts it. The buyer chooses the permissions and how long the access lasts. The buyer can choose 30 days, 7 days, or 1 day.
5. The buyer allows access. The shop shows a short page that names the host of the client, and the browser goes back to the client with an authorization code.
6. The client sends the code to the token endpoint. It gets a short-lived access token and a refresh token. An access token is valid for 10 minutes. A refresh token works once. Each refresh gives a new refresh token.
7. The client calls `/mcp` with the access token.

The buyer can see all connected apps on the page `/customer/connected-apps`, and can disconnect an app there. A disconnected app loses its access at once. A company administrator with the permission to manage the connected apps of the company sees the apps of all company users on the page `/company/connected-apps`, and can revoke them there.

### Consent

A consent is the approval of one client by one buyer. It is for a set of permissions, one principal, and one store. Every call of the assistant runs under a consent. When the consent ends or the buyer disconnects the app, the tokens stop working. The shop keeps a record of the events of each consent, such as the grant and the revocation.

### Separate keys

The feature signs its access tokens with its own key pair and encrypts its refresh tokens with its own key. A token of an assistant never works as a Storefront token, and a Storefront token never works for an assistant. Create separate keys for the feature in each production environment. Demo shops, test environments, and local development can reuse the Storefront keys. For the steps, see [Set up the configuration](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#2-set-up-the-configuration).

The keys of the feature decide how the tokens are kept apart:

- **With a separate key pair for the feature,** the signature already keeps the tokens apart. You can also replace the keys of the feature without signing out the buyers of your Storefront.
- **With the Storefront key pair,** the feature checks the claims of each token, so a Storefront token is refused. `AgenticCommerceTokenRejectingAccessTokenValidatorPlugin` keeps tokens of assistants out of your Storefront APIs.
- **With the Storefront encryption key,** the Storefront refresh grant refuses a refresh token of an assistant, because the token belongs to another client.

The feature does not check that the keys differ. If your project needs this check, add a plugin that implements `AgenticCommerceTokenPreIssuePluginInterface`. For details, see [Key separation check](/docs/dg/dev/ai/ai-commerce/agentic-commerce/extend-agentic-commerce.html#key-separation-check).

## Scopes

A scope is one permission, written as `area:action`. A token has only the scopes that the buyer allowed on the consent page. A client can never get more scopes than its own limit, which the project sets for it.

<div class="width-100">

| SCOPE | WHAT THE CLIENT MAY DO |
| --- | --- |
| `catalog:read` | Search and read products, prices, and availability. |
| `company:read` | Read the company, the business unit, and the business unit addresses of the company user. |
| `cart:read` | Read carts. |
| `cart:write` | Add products to a cart or remove them, and get a link that opens a cart in the shop. Opening the link makes the cart the active cart of the buyer, so the link needs this scope and not `cart:read`. |
| `order:read` | Read orders. |
| `order:place` | Reserved for placing orders. No tool uses it in the current release, so the assistant cannot place orders even with this scope. |
| `agentic-commerce:principal-read` | Read who the token acts for: the consent, the client, the principal, and the scopes. |

</div>

## MCP tools

The tools are on the MCP endpoint `/mcp` of Glue Storefront, for example `https://glue-storefront.mysprykershop.com/mcp`, or `http://glue-storefront.eu.spryker.local/mcp` on a local Docker environment. A browser cannot open this address, because the endpoint answers only MCP requests with a token. Only a token of the feature reaches this endpoint. Before a tool runs, the shop checks that the token has the scope of the tool. A tool never reads data on its own. It calls the same Storefront API operation that the shop uses for this principal. A buyer sees only their own carts and orders.

<div class="width-100">

| TOOL | SCOPE | WHAT IT DOES |
| --- | --- | --- |
| `search_products` | `catalog:read` | Searches the catalog and returns abstract products with name, SKU, and price. |
| `get_product` | `catalog:read` | Returns one abstract product with its variants, its prices, and its availability. |
| `get_company_context` | `company:read` | Returns the company, the business unit, and the business unit addresses of the company user. |
| `get_cart` | `cart:read` | Returns one cart with its lines, or all carts of the principal. |
| `update_cart` | `cart:write` | Adds products to a cart, removes products from it, or both, and returns the new cart. The assistant first reads the cart with `get_cart` and passes the `etag` of the cart. When the cart changed in the meantime, the tool changes nothing and returns the current cart. |
| `get_order` | `order:read` | Returns one order with its lines and totals. |
| `get_cart_handoff_link` | `cart:write` | Returns a link that opens a cart in the shop, and the time when the link ends. |

</div>

## Cart hand-off

The cart hand-off moves the buyer from the assistant to the shop. The assistant calls `get_cart_handoff_link` for a cart. The shop answers with a link in the form `https://www.mysprykershop.com/agentic-commerce/cart-handoff/<token>`.

- The link works one time and is valid for 15 minutes. A project can change this time with `AgenticCommerceConfig::getCartHandoffLifetimeInSeconds()` in Zed.
- The buyer opens the link in a browser. If the buyer is not signed in, the shop asks for a sign-in and then continues with the link.
- The shop checks that the link belongs to the signed-in buyer, makes the cart the active cart, and shows it.
- Every other case, for example an old link or a link of another buyer, shows a message that the cart cannot be opened.

## Security

- The consent page cannot be shown in a frame of another site.
- A client must register, or use a Client ID Metadata Document, before it is used. A client that registers itself is marked as not verified on the consent page. A client that uses a Client ID Metadata Document shows the host of its document instead. The project decides which scopes such clients may ask for, and which redirect hosts are allowed.
- Rate limits can protect the registration, token, and authorization requests.
- A kill switch turns delegated access off for one store. For details, see [Kill switch](#kill-switch).
- The shop never gives a token of the feature to a Storefront endpoint, and never accepts a Storefront token on the endpoints of the feature.

### Kill switch

The kill switch turns delegated access off for one store, for example when an AI client misbehaves. While it is off, the following happens in this store:

- Glue Storefront refuses every MCP call, the token requests, and the client registrations. It answers with status `503`, the OAuth error `temporarily_unavailable`, and the header `Retry-After: 300`. Assistants that are already connected lose their access at once. Their consents stay valid.
- The authorization, consent, and cart hand-off pages in Yves show that connecting apps is temporarily unavailable, with status `503`.
- The pages for connected apps, the revocation endpoint, and the metadata documents stay available, so buyers can still disconnect apps.

The switch is a key per store in the Redis database of the feature. Yves and Glue Storefront read the same key, so a change applies to both at once. The switch stays off until you switch it on again.

In the current release, there is no Back Office page and no console command for the kill switch. Call the methods of `AgenticCommerceClient` from your project code, for example from a console command of your own. Get the client through the dependency provider of your module, as for any other client, and pass the store name:

```php
$agenticCommerceClient->disableAgenticCommerce('DE');
$agenticCommerceClient->enableAgenticCommerce('DE');
```

## Current limitations

The following parts are not available in the current release. Do not plan on them yet:

- The assistant cannot place orders for the buyer. The buyer finishes the purchase in the shop.
- The assistant has no tools for shopping lists, reorders, quote requests, or quote approval.
- The Back Office has no pages to see or manage clients and consents.
- The project has no console commands to register, block, or unblock a client. A client registers itself.
- A project cannot limit a consent with a budget, an order limit, a list of merchants, or a list of categories.
- A change to a customer or a company user does not end the consents of that person.
- The feature has no support for the Universal Commerce Protocol (UCP).
