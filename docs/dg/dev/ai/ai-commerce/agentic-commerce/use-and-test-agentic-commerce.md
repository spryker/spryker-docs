---
title: Use and test the Agentic Commerce feature
description: Learn how to try the Agentic Commerce feature as a buyer, from connecting an AI assistant to ordering the cart in the shop, on a local or a cloud environment.
last_updated: Dec 14, 2026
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

## Prerequisites

- The feature is installed as described in [Install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html), and dynamic client registration is on.
- You have a buyer for the test: a customer with a company user who signs in with a password. A buyer who uses a Single Sign-On login cannot connect an app, because the consent page needs a sign-in with a password.
- You have Claude Code, or another MCP client that supports OAuth.
- On a local environment with `http`, you have `curl`, `openssl`, and `jq`.

The examples use the host names of the local Docker environment of the B2B Demo Marketplace: [yves.eu.spryker.local](http://yves.eu.spryker.local) for the shop and `glue-storefront.eu.spryker.local` for Glue Storefront. Replace them with the host names of your environment.

## 1) Connect the assistant

How you connect the assistant depends on whether Glue Storefront runs with `https`.

### Connect on an environment with https

On a cloud environment, add the MCP endpoint and sign in from the client:

```bash
claude mcp add --transport http spryker-shop https://glue-storefront.mysprykershop.com/mcp
```

In Claude Code, run `/mcp`, select `spryker-shop`, and select **Authenticate**. The browser opens the authorization page of the shop. Continue with [2) Allow access as the buyer](#2-allow-access-as-the-buyer).

### Connect on a local environment with http

MCP clients send OAuth tokens only over `https`, or to `localhost`, `127.0.0.1`, and `[::1]`. A local Docker environment serves Glue Storefront over `http`, so the sign-in of the client fails with this message:

```text
Refusing to send credentials to non-https token endpoint 'http://glue-storefront.eu.spryker.local/oauth/token'.
```

On a local environment, get the token yourself and give it to the client as a header.

{% info_block warningBox "Use one terminal" %}

Run all the following commands in the same terminal window. The commands keep values in shell variables, and each step uses the values of the steps before it. In a new terminal window, the variables are empty, and the token request fails.

{% endinfo_block %}

1. Set the address of Glue Storefront:

```bash
GLUE=http://glue-storefront.eu.spryker.local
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

Print the address of the authorization page:

```bash
echo "http://yves.eu.spryker.local/connect/authorize?response_type=code\
&client_id=$CLIENT_ID\
&redirect_uri=http%3A%2F%2F127.0.0.1%3A33418%2Fcallback\
&scope=catalog%3Aread+company%3Aread+cart%3Aread+cart%3Awrite\
&state=test\
&code_challenge=$CHALLENGE\
&code_challenge_method=S256\
&resource=http%3A%2F%2Fglue-storefront.eu.spryker.local%2Fmcp"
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

An access token is valid for 10 minutes, and the client cannot refresh a token that it got as a header. When the token ends, repeat steps 2–6 in the same terminal window. The file holds a valid token, so delete it after the test.

## 2) Allow access as the buyer

1. On the authorization page, sign in as the buyer.
2. On the consent page, check the following:
   - The page names the app that asks for access.
   - The page lists the permissions: read the company, read the catalog, and read and change carts.
   - You can choose how long the access lasts: 30 days, 7 days, or 1 day.
3. Select **Allow access**. The shop sends the browser back to the client, and the client shows that it is connected. On a local environment with `http`, the browser shows that the page cannot be reached instead. Continue with step 3 of [Connect on a local environment with http](#connect-on-a-local-environment-with-http).

## 3) Let the assistant fill a cart

The assistant cannot create a cart. Before you start, create a cart for the buyer in the shop, for example `Office tablet`.

In the client, ask the assistant to find a product and put it into a cart, and to give you the link to the cart. For example:

```text
Put one white Samsung Galaxy Tab into my cart "Office tablet", then give me the link to check it out in the shop.
```

Check that the assistant does the following:

- It finds the product with `search_products` and reads its variants with `get_product`.
- It reads the cart with `get_cart` and adds the product with `update_cart`.
- It gives you a link in the form `http://yves.eu.spryker.local/agentic-commerce/cart-handoff/<token>` from `get_cart_handoff_link`.

## 4) Open the cart and order it in the shop

1. Open the link in the browser within 15 minutes. If you are not signed in, the shop asks you to sign in and then continues with the link.
2. Check that the shop shows the cart with the product that the assistant added. The cart is now your active cart.
3. Check out and place the order as usual.

The link works one time. When you open it a second time, the shop shows that the cart cannot be opened.

## 5) Disconnect the assistant

1. Open [http://yves.eu.spryker.local/customer/connected-apps](http://yves.eu.spryker.local/customer/connected-apps). Check that the app is in the list with its permissions.
2. Select **Disconnect** for the app.
3. In the client, ask the assistant to show your carts. Check that the shop refuses the request and that the assistant tells you that it has no access anymore.

To try the company view, sign in as a company administrator with the permission to manage the connected apps of the company, and open [http://yves.eu.spryker.local/company/connected-apps](http://yves.eu.spryker.local/company/connected-apps). The page lists the apps of all company users and lets the administrator revoke them.

## Troubleshooting

### The cart link shows "You are already logged in as customer, please logout first, then proceed"

**Cause:** The project has the AgentPage module. Up to and including the current release, the default path pattern of the agent area, `\/agent(.+)?\/(?!login$).+`, also matches `/agentic-commerce/cart-handoff/<token>`. The shop then sends the buyer to the agent login instead of the cart.

**Solution:** Set a pattern that matches only the `/agent` segment and the `/agent-*` segments, in `config/Shared/config_default.php`:

```php
use SprykerShop\Shared\AgentPage\AgentPageConstants;

$config[AgentPageConstants::AGENT_FIREWALL_REGEX] = '\/agent(-[^\/]+)?\/(?!login$).+';
```

A fix of the default pattern in the AgentPage module is planned.

Until you fix the pattern, open the cart in the shop: in the cart menu of the header, switch to the cart that the assistant filled.

### The client shows "Refusing to send credentials to non-https token endpoint"

**Cause:** Glue Storefront runs with `http`, and the client sends tokens only over `https`.

**Solution:** Get the token yourself, as described in [Connect on a local environment with http](#connect-on-a-local-environment-with-http).

### Claude Code shows "MCP config is not a valid JSON"

**Cause:** `spryker-shop-mcp.json` holds an error response instead of a token, because the token request failed. The token request returns `invalid_grant` in these cases:

- The code was already used, or it expired.
- The PKCE values or the client ID changed after you opened the authorization page, for example because you ran a step again or used a new terminal window.
- The copied code includes more than the value of the `code` parameter, for example `&state=test`.

**Solution:** Repeat steps 2–6 of [Connect on a local environment with http](#connect-on-a-local-environment-with-http) in the same terminal window, and copy only the value of the `code` parameter.

### Claude Code shows "Version negotiation probe timed out after 5000ms"

**Cause:** Claude Code waits 5 seconds for the first answer of the MCP server. On a local environment that has just started, the first request to `/mcp` can take longer.

**Solution:** Start Claude Code again with the same command. The following requests are faster. The token stays valid for 10 minutes after the token request.

### The client lists no tools of the shop

**Cause:** The access token ended, or the buyer disconnected the app.

**Solution:** Get a new token and start the client again.
