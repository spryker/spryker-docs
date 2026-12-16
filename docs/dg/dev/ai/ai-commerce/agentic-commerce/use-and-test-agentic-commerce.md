---
title: Use and test the Agentic Commerce feature
description: Learn how to try the Agentic Commerce feature as a buyer, from connecting an AI assistant to ordering the cart in the shop, on a local or a cloud environment.
last_updated: Dec 16, 2026
template: howto-guide-template
label: early-access
keywords: ai, agentic commerce, mcp, model context protocol, oauth, consent, cart hand-off, test, try, claude code, local environment
related:
  - title: Agentic Commerce
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html
  - title: Install the Agentic Commerce feature
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html
  - title: Storefront MCP server
    link: docs/dg/dev/ai/ai-commerce/storefront-mcp-server/storefront-mcp-server.html
---

<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>

This document describes how to try the [Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html) as a buyer. You connect an AI assistant to the shop, let it fill a cart, order the cart in the shop, and then disconnect the assistant. The steps use Claude Code as the MCP client. Any MCP client that supports OAuth works the same way.

{% info_block warningBox "Early access" %}

This is an early-access preview. The interface, the configuration, and the package versions can change before the general release.

{% endinfo_block %}

## What you can try in the current release

| STEP | WHAT HAPPENS |
| --- | --- |
| Connect | The assistant registers itself in the shop. The buyer signs in, sees the name of the app and its permissions on the consent page, and allows access. |
| Shop | The assistant searches the catalog, reads the product with its variants, prices, and availability, and adds a product to a cart of the buyer. |
| Hand off | The assistant gives the buyer a link. The link opens the cart in the shop, and the buyer orders it as usual. |
| Disconnect | The buyer disconnects the app on the **Connected apps** page. The next request of the assistant is refused at once. |

The assistant cannot place orders, and you cannot set spending limits yet. For the full list, see [Current limitations](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html#current-limitations).

## Choose how you connect

| WHERE THE SHOP RUNS | WHAT YOU DO |
| --- | --- |
| A deployed shop with `https`, for example a cloud environment | Add the shop to the client with one command, as described in [1) Connect the assistant](#1-connect-the-assistant), and follow the steps of this document in order. |
| Your own machine with `http`, for example a local Docker environment | For developers: get the token in a terminal, as described in [Connect on a local environment with http](#connect-on-a-local-environment-with-http). Then continue with [3) Let the assistant fill a cart](#3-let-the-assistant-fill-a-cart). |

## Prerequisites

- The feature is installed as described in [Install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html), and dynamic client registration or Client ID Metadata Documents are on.
- You have a buyer for the test: a customer with a company user who signs in with a password. In the demo data of the B2B Demo Marketplace, this is, for example, `spencor.hopkin@acme.com`. A buyer who uses a Single Sign-On login cannot connect an app, because the consent page needs a sign-in with a password.
- You have Claude Code, or another MCP client that supports OAuth.

On a local environment with `http`, you also need `curl`, `openssl`, and `jq`.

The examples use `www.mysprykershop.com` for the shop and `glue-storefront.mysprykershop.com` for Glue Storefront. On the local Docker environment of the B2B Demo Marketplace, the host names are [yves.eu.spryker.local](http://yves.eu.spryker.local) and `glue-storefront.eu.spryker.local`. Replace them with the host names of your environment.

The MCP endpoint is on the host of the Glue application that serves the Storefront API. Depending on the deploy file, this host starts with `glue-storefront.` or with `glue.`. To check a host, open `/.well-known/oauth-authorization-server` on it, for example `https://glue-storefront.mysprykershop.com/.well-known/oauth-authorization-server`. On the right host, the answer is a JSON document, and its `issuer` field is the address of this host.

## 1) Connect the assistant

Add the MCP endpoint of the shop to the client:

```bash
claude mcp add --transport http spryker-shop https://glue-storefront.mysprykershop.com/mcp
```

In Claude Code, run `/mcp`, select `spryker-shop`, and select **Authenticate**. The browser opens the authorization page of the shop. Continue with [2) Allow access as the buyer](#2-allow-access-as-the-buyer).

If the shop runs on your own machine over `http`, connect as described in [Connect on a local environment with http](#connect-on-a-local-environment-with-http) instead.

## 2) Allow access as the buyer

1. On the authorization page, sign in as the buyer.
2. On the consent page, check the following:
   - The page names the app that asks for access.
   - The page lists the permissions: read the company, read the catalog, and read and change carts.
   - The page says that the app cannot place orders.
   - You can choose how long the access lasts: 30 days, 7 days, or 1 day.
3. Select **Allow access**. The shop shows a short page with the text **Taking you back to localhost.** and then sends the browser back to the client. If the browser stays on this page, select **Continue**. The client shows that it is connected. On a local environment with `http`, the browser shows that the page cannot be reached instead. Continue with step 3 of [Connect on a local environment with http](#connect-on-a-local-environment-with-http).

## 3) Let the assistant fill a cart

The assistant cannot create a cart. Before you start, make sure that the buyer has a cart in the shop, or create one. A buyer of the demo data usually has the cart `My Cart`.

In the client, ask the assistant to find a product and put it into a cart, and to give you the link to the cart. Use a product and a cart of your shop. For example, with the demo data of the B2B Demo Marketplace:

```text
Put one Condensate Return Pump Unit into my cart "My Cart", then give me the link to check it out in the shop.
```

Check that the assistant does the following:

- It finds the product with `search_products` and reads its variants with `get_product`.
- It reads the cart with `get_cart` and adds the product with `update_cart`.
- It gives you a link in the form `https://www.mysprykershop.com/agentic-commerce/cart-handoff/<token>` from `get_cart_handoff_link`. The link starts with the address of the shop, not with the address of Glue Storefront.

The shop applies the same rules as for a buyer in the storefront. If the shop refuses a product, for example because it is discontinued, the assistant tells you the reason. Ask for another product.

## 4) Open the cart and order it in the shop

1. Open the link in the browser within 15 minutes. If you are not signed in, the shop asks you to sign in and then continues with the link.
2. Check that the shop shows the cart with the product that the assistant added. The cart is now your active cart.
3. Check out and place the order as usual.

The link works one time. When you open it a second time, the shop shows that the cart cannot be opened.

## 5) Disconnect the assistant

1. Open the **Connected apps** page of the shop, `/customer/connected-apps`. On the local environment of the B2B Demo Marketplace, this is [http://yves.eu.spryker.local/customer/connected-apps](http://yves.eu.spryker.local/customer/connected-apps). Check that the app is in the list with its permissions, the time of its last use, and the time when its access ends.
2. Select **Disconnect** for the app.
3. In the client, ask the assistant to show your carts. Check that the shop refuses the request and that the assistant tells you that it has no access anymore.

To try the company view, sign in as a company administrator with the permission to manage the connected apps of the company, and open `/company/connected-apps`. On the local environment of the B2B Demo Marketplace, this is [http://yves.eu.spryker.local/company/connected-apps](http://yves.eu.spryker.local/company/connected-apps). The page lists the apps of all company users and lets the administrator revoke them.

## Connect on a local environment with http

{% info_block infoBox "For developers" %}

You need this section only when the shop runs on your own machine over `http`. On a deployed shop with `https`, connect as described in [1) Connect the assistant](#1-connect-the-assistant).

{% endinfo_block %}

MCP clients send OAuth tokens only over `https`, or to `localhost`, `127.0.0.1`, and `[::1]`. A local Docker environment serves Glue Storefront over `http`, so the sign-in of the client fails with this message:

```text
Refusing to send credentials to non-https token endpoint 'http://glue-storefront.eu.spryker.local/oauth/token'.
```

On a local environment, get the token yourself and give it to the client as a header.

{% info_block warningBox "Use one terminal" %}

Run all the following commands in the same terminal window. The commands keep values in shell variables, and each step uses the values of the steps before it. In a new terminal window, the variables are empty, and the token request fails.

{% endinfo_block %}

1. Set the addresses of Glue Storefront and of the shop:

```bash
GLUE=http://glue-storefront.eu.spryker.local
YVES=http://yves.eu.spryker.local
```

Register a test client. The redirect address does not need to answer.

```bash
REGISTRATION=$(curl -s -X POST "$GLUE/oauth/register" \
  -H 'Content-Type: application/json' \
  -d '{
    "client_name": "Claude",
    "redirect_uris": ["http://127.0.0.1:33418/callback"],
    "token_endpoint_auth_method": "none",
    "grant_types": ["authorization_code", "refresh_token"],
    "response_types": ["code"],
    "scope": "catalog:read company:read cart:read cart:write"
  }')
CLIENT_ID=$(printf '%s' "$REGISTRATION" | jq -er '.client_id // empty') \
  && echo "Client ID: $CLIENT_ID" \
  || echo "Registration failed: $REGISTRATION"
```

Make sure the output starts with `Client ID:`.

2. Create the PKCE values:

```bash
VERIFIER=$(openssl rand -hex 32)
CHALLENGE=$(printf '%s' "$VERIFIER" | openssl dgst -sha256 -binary | openssl base64 | tr '+/' '-_' | tr -d '=\n')
```

Encode the address of the MCP endpoint for the authorization page:

```bash
RESOURCE=$(jq -rn --arg resource "$GLUE/mcp" '$resource | @uri')
```

Print the address of the authorization page:

```bash
echo "$YVES/connect/authorize?response_type=code\
&client_id=$CLIENT_ID\
&redirect_uri=http%3A%2F%2F127.0.0.1%3A33418%2Fcallback\
&scope=catalog%3Aread+company%3Aread+cart%3Aread+cart%3Awrite\
&state=test\
&code_challenge=$CHALLENGE\
&code_challenge_method=S256\
&resource=$RESOURCE"
```

The token request in step 4 works only with the PKCE values that belong to this address. If you create the PKCE values again, print and open the address again.

3. Open the printed address in the browser, and allow access as described in [2) Allow access as the buyer](#2-allow-access-as-the-buyer). The browser then goes to `http://127.0.0.1:33418/callback` and shows that the page cannot be reached. This is expected. In the address bar, copy only the value of the `code` parameter: the text after `code=` and before `&state=test`.

Store the code. Replace `paste-the-code-here` with the copied value:

```bash
CODE='paste-the-code-here'
```

A code works one time and only for a short time. Continue with the next step at once.

4. Exchange the code for a token:

```bash
RESPONSE=$(curl -s -X POST "$GLUE/oauth/token" \
  --data-urlencode grant_type=authorization_code \
  --data-urlencode "code=$CODE" \
  --data-urlencode redirect_uri=http://127.0.0.1:33418/callback \
  --data-urlencode "client_id=$CLIENT_ID" \
  --data-urlencode "code_verifier=$VERIFIER" \
  --data-urlencode "resource=$GLUE/mcp")
TOKEN=$(printf '%s' "$RESPONSE" | jq -er '.access_token // empty') \
  && echo "Token received." \
  || echo "Token request failed: $RESPONSE"
```

Make sure the output is `Token received.` If the token request fails, repeat steps 2–4.

5. Write the MCP configuration:

```bash
[ -n "$TOKEN" ] \
  && jq -n --arg url "$GLUE/mcp" --arg token "$TOKEN" \
    '{mcpServers: {"spryker-shop": {type: "http", url: $url, headers: {Authorization: ("Bearer " + $token)}}}}' \
    > spryker-shop-mcp.json \
  && echo "Wrote spryker-shop-mcp.json" \
  || echo "No token. Repeat steps 2-4."
```

6. In the same folder, start Claude Code with only the shop as MCP server:

```bash
claude --strict-mcp-config --mcp-config spryker-shop-mcp.json
```

On a local environment that has just started, Claude Code can stop with `Version negotiation probe timed out after 5000ms`. Start Claude Code again with the same command. For details, see [Troubleshooting](#claude-code-shows-version-negotiation-probe-timed-out-after-5000ms).

An access token is valid for 10 minutes, and the client cannot refresh a token that it got as a header. When the token ends, repeat steps 2–6 in the same terminal window. The file holds a valid token, so delete it after the test.

Continue with [3) Let the assistant fill a cart](#3-let-the-assistant-fill-a-cart).

## Troubleshooting

<!-- vale Spryker.over-politeness = NO -->
### The cart link shows "You are already logged in as customer, please logout first, then proceed"
<!-- vale Spryker.over-politeness = YES -->

**Cause:** The project has the AgentPage module. Up to and including the current release, the default path pattern of the agent area, `\/agent(.+)?\/(?!login$).+`, also matches `/agentic-commerce/cart-handoff/<token>`. The shop then sends the buyer to the agent login instead of the cart.

**Solution:** Set a pattern that matches only the `/agent` segment and the `/agent-*` segments, in `config/Shared/config_default.php`:

```php
use SprykerShop\Shared\AgentPage\AgentPageConstants;

$config[AgentPageConstants::AGENT_FIREWALL_REGEX] = '\/agent(-[^\/]+)?\/(?!login$).+';
```

A fix of the default pattern in the AgentPage module is planned.

Until you fix the pattern, open the cart in the shop: in the cart menu of the header, switch to the cart that the assistant filled.

### Claude Code shows "This service doesn't accept sign-ins from Claude Code"

**Cause:** The shop does not let the client register itself. The metadata of the authorization server, `https://glue-storefront.mysprykershop.com/.well-known/oauth-authorization-server`, has neither `registration_endpoint` nor `"client_id_metadata_document_supported": true`. Both are off by default.

**Solution:** Switch on one or both ways of registration in `config/Shared/config_default.php`, as described in [Install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#2-set-up-the-configuration):

```php
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConstants;

$config[AgenticCommerceConstants::CLIENT_ID_METADATA_DOCUMENT_ENABLED] = true;
$config[AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_ENABLED] = true;
$config[AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST] = ['claude.ai', '127.0.0.1', 'localhost'];
```

Claude Code uses the redirect address `http://localhost:<port>/callback`. With dynamic registration on and an empty allowlist, the shop refuses this address.

Check the metadata again. It now has `registration_endpoint` or `client_id_metadata_document_supported`. In Claude Code, remove the server with `claude mcp remove spryker-shop`, add it again, and authenticate.

If you cannot change the configuration, register a client by hand, as described in [Register an OAuth client](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#register-an-oauth-client), with the redirect address `http://localhost:<port>/callback`. Then add the server with the client ID and the same port:

```bash
claude mcp add --transport http --client-id <client_id> --callback-port <port> spryker-shop https://glue-storefront.mysprykershop.com/mcp
```

### Claude Code shows "The request could not be processed" after you allow access

**Cause:** The token endpoint of the shop answers with the OAuth error `server_error`. A known cause is an empty `AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY`, for example because the environment variable of the key is not set on this environment. The consent page still works, so the error shows only after **Allow access**.

**Solution:** Set the refresh token encryption key for this environment, as described in [Install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#2-set-up-the-configuration), and deploy. Then authenticate again.

### The client cannot register, and the shop answers with status 429

**Cause:** The rate limit for client registrations is reached. By default, the shop accepts 10 registrations in one hour and then refuses registrations for one hour. This happens when you remove and add the server many times, or when a script registers a new client on each run.

**Solution:** Wait until the time in the `Retry-After` header of the response is over. To avoid the limit, keep the server in the client, or register one client by hand and reuse its client ID with `--client-id`, as described in [Claude Code shows "This service doesn't accept sign-ins from Claude Code"](#claude-code-shows-this-service-doesnt-accept-sign-ins-from-claude-code).

### The shop refuses a client that worked before with invalid_client

**Cause:** The shop does not know the client anymore. This happens on a test or demo environment that creates its database again with each deployment. The clients that registered themselves are lost with it.

**Solution:** In Claude Code, remove the server with `claude mcp remove spryker-shop`, add it again, and authenticate. The client registers itself again.

### The cart link has the wrong host

**Cause:** Glue Storefront builds the link from `ApplicationConstants::BASE_URL_YVES`. In the Glue Storefront application, this value is not the public address of the shop. For example, in an environment that is built with the Docker SDK, the Glue applications do not get the `SPRYKER_FE_HOST` variable, and a configuration that builds the address only from this variable gives a placeholder host.

**Solution:** In `config/Shared/config_default.php`, make sure that `ApplicationConstants::BASE_URL_YVES` is the public address of the shop in every application, also in Glue Storefront. Check the result as described in [Install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#2-set-up-the-configuration): `authorization_endpoint` in the metadata of the authorization server starts with the address of the shop.

### The browser does not open the authorization page

**Cause:** `authorization_endpoint` in the metadata of the authorization server has the port `80` with `https`, for example `https://www.mysprykershop.com:80/connect/authorize`. A TLS connection to port 80 fails. This happens when `ApplicationConstants::BASE_URL_YVES` adds the port of the frontend to an `https` URL, and `AUTHORIZATION_ENDPOINT` is built from it.

**Solution:** Build `BASE_URL_YVES` without a port when the port is `80` or `443`, or set `AgenticCommerceConstants::AUTHORIZATION_ENDPOINT` to the full URL without a port.

### The client shows "Refusing to send credentials to non-https token endpoint"

This happens only on a local environment with `http`.

**Cause:** Glue Storefront runs with `http`, and the client sends tokens only over `https`.

**Solution:** Get the token yourself, as described in [Connect on a local environment with http](#connect-on-a-local-environment-with-http).

### Claude Code shows "MCP config is not a valid JSON"

This happens only on a local environment with `http`.

**Cause:** `spryker-shop-mcp.json` holds an error response instead of a token, because the token request failed. The token request returns `invalid_grant` in these cases:

- The code was already used, or it expired.
- The PKCE values or the client ID changed after you opened the authorization page, for example because you ran a step again or used a new terminal window.
- The copied code includes more than the value of the `code` parameter, for example `&state=test`.

**Solution:** Repeat steps 2–6 of [Connect on a local environment with http](#connect-on-a-local-environment-with-http) in the same terminal window, and copy only the value of the `code` parameter.

### Claude Code shows "Version negotiation probe timed out after 5000ms"

This happens only on a local environment with `http`.

**Cause:** Claude Code waits 5 seconds for the first answer of the MCP server. On a local environment that has just started, the first request to `/mcp` can take longer.

**Solution:** Start Claude Code again with the same command. The following requests are faster. The token stays valid for 10 minutes after the token request.

### The client lists no tools of the shop

**Cause:** The access token ended, or the buyer disconnected the app.

**Solution:** On a deployed shop, run `/mcp` in Claude Code, select `spryker-shop`, and select **Authenticate** again. On a local environment, repeat steps 2–6 of [Connect on a local environment with http](#connect-on-a-local-environment-with-http).
