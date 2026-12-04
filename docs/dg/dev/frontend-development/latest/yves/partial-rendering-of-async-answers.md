---
title: Partial rendering of async answers in Yves
description: Learn how to keep parts of a page unchanged, load costly parts later, and update page parts outside the answer target with the fragment key in Yves templates.
keywords: ShopUi, shop-ui, fragment, memo, defer, lazy, out-of-band, global state, ajax-renderer, cart page
last_updated: Dec 3, 2026
template: howto-guide-template
related:
  - title: Upgrade the CartPage module
    link: docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-cartpage-module.html
---

An async answer of Yves, such as a cart action, used to replace its whole target with new markup. For a cart with 150 rows, that meant 1.5 to 3 MB of markup, a server that renders every row again, and a browser that rebuilds the page and loses focus and typed text.

Starting from `spryker-shop/shop-ui` version 2.11.0, a template can mark the parts of the markup that need not be rendered or sent again. The cart page of CartPage 4.0.0 uses it. The page keeps the parts it already shows, updates the changed ones in place, and loads the costly ones when they come into view.

## Requirements

- `spryker-shop/shop-ui` 2.11.0 or later and `twig/twig` 3.15 or later.
- `MemoizedIncludeEventDispatcherPlugin` in the Yves event dispatcher plugin stack. Without it, every `fragment` key renders like a plain include, and the page behaves as before.

**src/Pyz/Yves/EventDispatcher/EventDispatcherDependencyProvider.php**

```php
protected function getEventDispatcherPlugins(): array
{
    return [
        ...
        new MemoizedIncludeEventDispatcherPlugin(),
    ];
}
```

## The fragment key

Add `fragment` to an `include … only` of a component, or to a `{% raw %}{% widget … only %}{% endraw %}` call:

| VALUE | EFFECT |
| --- | --- |
| `'memo'` | The server renders the include only when anything it receives changed. |
| `{ memo: [subject] }` | The same, but only a change of the subject counts. |
| `{ memo: true }` on a widget | The widget depends on nothing but the page. |
| `'defer'` | The first 10 calls render with the answer, the others load when they come into view. |
| `{ memo: [subject], lazy: {} }` | The first rows render with the answer, the rest loads when it comes into view. |

### Keep unchanged parts: memo

{% raw %}

```twig
{% include molecule('product-cart-item', 'CartPage') with {
    data: {...},
    fragment: { memo: [cartItem, data.cart.priceMode | default(null)] },
} only %}
```

{% endraw %}

The page sends the parts it shows with each request. For a part that did not change, the server skips the render and the page keeps what it has. A changed part is updated in place, so focus, scroll position and typed text stay.

The subject must name everything the markup prints. What it leaves out keeps a stale part on the page.

### Load costly parts later: defer

{% raw %}

```twig
{% widget 'CartItemNoteFormWidget' args [data.product, data.cart] with {
    data: {...},
    fragment: 'defer',
} only %}{% endwidget %}
```

{% endraw %}

The server renders the first calls of the answer and leaves a marker for the rest. The page requests the marked parts when they come into view. The final markup is the same as without `defer`.

Defer only in GET answers that are safe to repeat: the page requests the same address again.

### Load long lists in batches: lazy

{% raw %}

```twig
{% include molecule('product-cart-item', 'CartPage') with {
    data: {...},
    fragment: { memo: [...], lazy: { eager: 20, batch: 20 } },
} only %}
```

{% endraw %}

The server renders the first rows of the answer and leaves a marker for the rest. The page requests the next rows when the end of the loaded list is less than a screen below the viewport, and asks again until the list is complete. While rows are still missing, the list element carries `aria-busy="true"`.

- The first answer holds `eager` rows, 20 by default. A request that sends the `X-Viewport-Height` header gets as many rows as cover two such heights, up to 60 rows. `ajax-provider` sends the header when it has the `send-viewport-height` attribute.
- `lazy: true` and `lazy: {}` take the defaults. `batch` defaults to `ShopUiConfig::getDeferredIncludeBatchSize()`.
- Deferred blocks inside a loaded row follow the `eager` limit of their own `defer` key, so `fragment: { defer: { eager: 0 } }` keeps them out of scrolled-in rows too.
- An action keeps the markers, renders a changed row in place and drops a removed one.

The content below the list moves down as rows arrive. Find-in-page and printing see the loaded rows only.

### Limits

| LIMIT | DEFAULT | HOW TO CHANGE IT |
| --- | --- | --- |
| Deferred calls that render with the answer | 10 | `fragment: { defer: { eager: N } }` in the call. |
| Lazy rows that render with the first answer | 20 | `fragment: { lazy: { eager: N } }` in the call. |
| Parts loaded per request | 20 | `batch: N` in the call, or `ShopUiConfig::getDeferredIncludeBatchSize()` for all calls. |
| Lazy rows that render at once for a tall screen | 60 | Not configurable. |
| Estimated row height used to cover the screen | 200 px | Not configurable. |

The page lists the parts it requests in the `X-Memo-Wanted` header. If a proxy or load balancer limits the header size, lower `getDeferredIncludeBatchSize()`.

## Update page parts outside the target

An answer can carry a page part that sits outside its target, such as the cart in the header:

{% raw %}

```twig
{# in the answer #}
<template data-out-of-band="mini-cart">
    {% widget 'MiniCartWidget' args [cartQuantity] only %}{% endwidget %}
</template>

{# on the page #}
<li class="menu__item" data-out-of-band-target="mini-cart">...</li>
```

{% endraw %}

The page morphs the content of the template into every element with a matching `data-out-of-band-target`. A project whose header renders the cart differently marks its own elements. Without the mark, that part stays unchanged.

## Share a value between templates

A page sets a value once, and any template of the same request reads it:

{% raw %}

```twig
{% do setGlobalState({ isNewCarouselRenderingEnabled: true }) %}

{{ getGlobalStateByName('isNewCarouselRenderingEnabled') }}
```

{% endraw %}

A template of a module that must also work with an older ShopUi reads it as `globalState.getByName('name') ?? default`, which compiles without the new functions.

The functions `setGlobalState()`, `getGlobalState()`, `getGlobalStateByName()` and the global `globalState` are new in ShopUi. A project Twig function or global of the same name conflicts with them.

## Keep a message on screen

A flash message hides after 5 seconds. For a message the shopper must not miss, such as the result of a background action, pass the optional `persistent` attribute to `flash-message`, or `areMessagesPersistent: true` to `notification-area`:

{% raw %}

```twig
{% include organism('notification-area') with {
    data: {
        areMessagesPersistent: true,
    },
} only %}
```

{% endraw %}

The message stays until the shopper closes it or the next answer replaces it. The close icon of every flash message is now reachable with the keyboard: it has the `button` role and an accessible name, and Enter or Space closes the message.

## Debug fragments

Set `ShopUiConstants::IS_MEMOIZED_INCLUDE_DEBUG_HEADER_ENABLED` to `true`. Each answer then carries the `X-Memo-Debug` header, and the browser console logs it:

```text
held=223; molecule:product-cart-item:CartPage kept=196 rendered=1; page: kept 197, morphed 1; out-of-band: mini-cart=1
```

- A part that is `rendered` where you expected `kept`: its subject changed.
- `unhashable=...`: the subject holds an object that has no value form, such as a form, so the part renders on every request. Use scalars, arrays or transfers.
- `ineligible=...`: the `fragment` key of that call cannot apply. The reason is in brackets, for example `embed` or `no-only`.

## Common issues

| ISSUE | CAUSE | SOLUTION |
| --- | --- | --- |
| A part keeps old data after an action | The markup prints data that the subject does not list. | Add that data to the `memo` subject. |
| The header cart does not change after an action | The header has no `data-out-of-band-target` element. | Mark the header elements. |
| A JavaScript component loses its state after an action | It keeps its own copy of a field value. | Listen to the `value-morphed` event. |
| The `fragment` key reaches a component as an unused variable | ShopUi older than 2.11.0 or `twig/twig` older than 3.15. | Update the modules. |
