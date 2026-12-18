## Upgrading from version 3.x to version 4.0.0

In version 4.0.0 of the CartPage module, the cart page renders in parts and always works async. An async cart answer carries only the parts that changed, rows far below the screen load on scroll, and the quote is validated in the background instead of in every cart action. For more details, see [Partial rendering of async answers in Yves](/docs/dg/dev/frontend-development/latest/yves/partial-rendering-of-async-answers.html) and the [CartPage module release page](https://github.com/spryker-shop/cart-page/releases).

### Prerequisites

CartPage 4.0.0 requires `spryker-shop/shop-ui` 2.11.0 or later and `twig/twig` 3.15 or later. The `twig/twig` version is also required by `MemoizedIncludeEventDispatcherPlugin` of ShopUi: with the plugin registered and an older `twig/twig`, ShopUi logs a warning on every Yves request. If your project still builds Yves with the old frontend builder, follow [Upgrade to frontend builder v2 for Yves](/docs/dg/dev/upgrade-and-migrate/upgrade-to-frontend-builder-v2-for-yves.html) first.

### 1) Update the modules

```bash
composer require spryker-shop/cart-page:"^4.0.0" spryker-shop/shop-ui:"^2.11.0" --update-with-dependencies
```

We recommend that you also update the widgets adjusted for the cart page. They are optional: CartPage 4.0.0 works with their current versions.

```bash
composer update spryker-shop/product-measurement-unit-widget spryker-shop/product-relation-widget spryker-shop/quote-approval-widget spryker-shop/shopping-list-widget
```

- `product-measurement-unit-widget`, `quote-approval-widget`, `shopping-list-widget`: build forms and read the customer data once per request instead of once per cart row.
- `product-relation-widget`: renders the upselling block of the cart with the new carousel.

The add-to-shopping-list form of the updated `shopping-list-widget` reads the shopping lists cached in the session. Make sure `ShoppingListCollectionOutdatedPlugin` is registered in `ShoppingListSessionDependencyProvider::getShoppingListCollectionOutdatedPlugins()`, otherwise the form can show an outdated list.

### 2) Register the fragment plugin

Register `MemoizedIncludeEventDispatcherPlugin`. It turns on the `fragment` key of the cart templates and sets the `Vary` and `Cache-Control` headers of the cart answers. Without it, every async cart answer contains the full cart, but the background quote validation still works.

**src/Pyz/Yves/EventDispatcher/EventDispatcherDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\EventDispatcher;

use SprykerShop\Yves\ShopUi\Plugin\EventDispatcher\MemoizedIncludeEventDispatcherPlugin;
use Spryker\Yves\EventDispatcher\EventDispatcherDependencyProvider as SprykerEventDispatcherDependencyProvider;

class EventDispatcherDependencyProvider extends SprykerEventDispatcherDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\EventDispatcherExtension\Dependency\Plugin\EventDispatcherPluginInterface>
     */
    protected function getEventDispatcherPlugins(): array
    {
        return [
            ...
            new MemoizedIncludeEventDispatcherPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Open the **Cart** page, change the quantity of an item, and check the response of `cart/async/change-quantity` in the browser's network tab. It must carry the `Vary` header and be much smaller than the full cart page.

{% endinfo_block %}

### 3) Move the cart actions to the async routes

The synchronous cart actions were removed together with their routes. The cart forms and links of your project must post to the async routes:

<div class="width-100">

| REMOVED ROUTE | REPLACEMENT |
| --- | --- |
| `cart/remove` (`/cart/remove/{sku}/{groupKey}`) | `cart/async/remove` (`/cart/async/remove/{sku}/{groupKey}`) |
| `cart/change/quantity` (`/cart/change/{sku}`) | `cart/async/change-quantity` (`/cart/async/change-quantity/{sku}`) |
| `cart/update` (`/cart/update/{sku}`) | `cart/async/update` (`/cart/async/update/{sku}`) |
| `cart/quick-add` (`/cart/quick-add/{sku}`, GET) | `cart/async/quick-add` (`/cart/async/quick-add`, parameters `sku` and `quantity`) |

</div>

The matching `CartController` actions and the `CartPageRouteProviderPlugin::ROUTE_NAME_CART_REMOVE`, `ROUTE_NAME_CART_CHANGE`, `ROUTE_NAME_CART_CHANGE_QUANTITY`, `ROUTE_NAME_CART_UPDATE` and `ROUTE_NAME_CART_QUICK_ADD` constants were removed. Use the `CartPageAsyncRouteProviderPlugin::ROUTE_NAME_CART_ASYNC_*` constants.

A link that adds a product to the cart by opening `cart/quick-add/{sku}` no longer works. The old action added the product without a CSRF token, so replace such a link with a form that posts to `cart/async/quick-add`.

Rebuild the router cache:

```bash
console router:cache:warm-up
```

### 4) Remove the deleted configuration and plugins

Delete the following from your project, because the cart actions are always async and the cart page always loads the cart items and the upselling products by ajax:

<div class="width-100">

| REMOVED | REPLACEMENT |
| --- | --- |
| `CartPageConfig::isCartActionsAsyncModeEnabled()`, `IS_CART_ACTIONS_ASYNC_MODE_ENABLED` | None. |
| `CartPageConfig::isCartCartItemsViaAjaxLoadEnabled()`, `IS_CART_CART_ITEMS_VIA_AJAX_LOAD_ENABLED` | None. |
| `CartPageConfig::isLoadingUpsellingProductsViaAjaxEnabled()`, `IS_LOADING_UPSELLING_PRODUCTS_VIA_AJAX_ENABLED` | None. |
| `CartPageDependencyProvider::getCartPageWidgetPlugins()`, `PLUGIN_CART_PAGE_WIDGETS` | Render the widget in the cart template with `{% raw %}{% widget %}{% endraw %}`. |
| `CartPageDependencyProvider::PLUGIN_APPLICATION`, `CartPageFactory::getApplication()`, `CartPageFactory::getFlashMessenger()` | None. |
| `CartControllerProvider` | `CartPageRouteProviderPlugin` |
| The deprecated `ROUTE_CART*` constants of `CartPageRouteProviderPlugin` and `CartLockController` | The `ROUTE_NAME_*` constants. |
| `CartToShoppingListWidgetPluginInterface`, `QuantitySalesUnitWidgetPluginInterface`, `CartProductPackagingUnitWidgetPluginInterface` | The widgets named in their deprecation notes. |
| The deprecated widget plugins of the cart templates, such as `CheckoutBreadcrumbWidgetPlugin`, `CartOperationsWidgetPlugin`, `UpSellingProductsWidgetPlugin` and `DiscountSummaryWidgetPlugin` | The widgets named in their deprecation notes. |
| `CartItemsAttributeMapper::getAttributesMapByProductAbstract()` | None. |

</div>

The cart templates call `getCartQuantity()` directly, so make sure `CartTwigPlugin` is registered in the Yves Twig plugin stack:

**src/Pyz/Yves/Twig/TwigDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\Twig;

use SprykerShop\Yves\CartPage\Plugin\Twig\CartTwigPlugin;
use Spryker\Yves\Twig\TwigDependencyProvider as SprykerTwigDependencyProvider;

class TwigDependencyProvider extends SprykerTwigDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\TwigExtension\Dependency\Plugin\TwigPluginInterface>
     */
    protected function getTwigPlugins(): array
    {
        return [
            ...
            new CartTwigPlugin(),
        ];
    }
}
```

### 5) Update the project templates

Skip this step if your project does not override cart templates.

- **Removed `ajaxTriggerAttribute`.** The `cart-items-list`, `product-cart-items-list`, `product-cart-item`, `cart-summary`, `cart-upselling`, `cart-item-variant-selector`, `cart-quantity-input`, `ajax-cart-items`, `cart-change-quantity-form` and `remove-from-cart-form` templates no longer take this data key. They post to the async routes and carry `data-cart-ajax-form-submitter` themselves.
- **Removed `cart-item` molecule.** Use `product-cart-item`.
- **Renamed in `cart-items-list`.** The data key `isUpsellingProductsViaAjaxEnabled` is now `isCartItemsViaAjaxLoadEnabled`, and the block `staticUpsellingProducts` is now `staticCartItems`.
- **Removed in `page-layout-cart`.** The `isCartActionsAsyncModeEnabled` data key and the `syncCartChangeEvents` list. `asyncCartChangeEvents` stays the list your project overrides. Remove `syncCartChangeEvents` from the `eventTracker` settings of your project too: cart changes are reported as `CART_ITEMS_CHANGE`.
- **Quote validation blocks.** The cart page validates the quote in the background through the `cart-quote-validation` molecule. A project `page-layout-cart` must contain the `quoteValidationDueIn` and `quoteValidation` blocks. Without them, the quote is never validated on the cart page.
- **Header cart.** A cart answer updates the header cart in place. Mark the header elements your project renders with `data-out-of-band-target="mini-cart"` and `data-out-of-band-target="mini-cart-counter"`, as `navigation-top` and `side-drawer` of ShopUi do. Without the marks, the header cart stays unchanged after a cart action.
- **Read-only cart preview.** `page-layout-cart-preview` passes the new optional `isReadOnly` key to `product-cart-items-list`. A project that overrides the `cartItem` or `cartItemNote` blocks of the preview sets `isReadOnly: true` instead.

To get the speed-up in your own cart row, add the `fragment` keys to the row include, as described in [Partial rendering of async answers in Yves](/docs/dg/dev/frontend-development/latest/yves/partial-rendering-of-async-answers.html):

- `memo` with a subject keeps the rows that did not change. A row that prints data outside its subject keeps old data after an action.
- `lazy` next to `memo` loads the rows below the first screens on scroll. A row include without `lazy` renders all rows with the first answer, as before.
- `fragment: 'defer'` on heavy widgets inside a row, such as the item note form, loads them when the row comes into view.

Without these keys, the cart page of your project works, but every answer renders every row again.

### 6) Regenerate transfers and rebuild the frontend

CartPage 4.0.0 adds `CartPageViewArguments.isQuoteValidationDeferred` and more properties of the `Quote`, `Item` and `Currency` transfers.

```bash
console transfer:generate
console twig:cache:warmer
npm install
npm run yves
```

{% info_block warningBox "Verification" %}

Make sure the following applies on the **Cart** page:
- Changing the quantity of an item or removing an item updates the cart without a page reload, and the header cart shows the new quantity.
- With a cart of more than 20 rows, the rows below the screen load when you scroll to them.
- Deactivate a product that is in the cart. After the validation delay, the cart removes the item and shows a message that stays until you close it.

{% endinfo_block %}

## Upgrading from version 1.* to version 3.0.0

{% info_block infoBox %}

In order to dismantle the Horizontal Barrier and enable partial module updates on projects, a Technical Release took place. Public API of source and target major versions are equal. No migration efforts are required. [Contact us](https://spryker.com/en/support/) if you have any questions.

{% endinfo_block %}
