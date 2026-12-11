---
title: Install Google Analytics Event Tracking
description: Learn how to install Google Analytics Event Tracking, which lets Back Office users choose the storefront e-commerce events sent to Google Analytics 4.
last_updated: Dec 11, 2026
template: howto-guide-template
related:
  - title: Google Analytics Event Tracking
    link: docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking.html
  - title: Search Statistics
    link: docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html
redirect_from:
  - /docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/install-search-statistics.html
---

This document describes how to install and configure Google Analytics Event Tracking and Search Statistics.

After installation, the storefront can send e-commerce events to Google Analytics 4 (GA4), from product list views to completed
purchases. Back Office users can enable or disable individual events globally or for specific stores.

The installation instructions also explain how to configure Search Statistics, which displays storefront search data from GA4
in the Back Office.

The reference implementation is available in the B2B Marketplace demo shop.

## Prerequisites

Install the required features:

| NAME | INSTALLATION GUIDE |
| --- | --- |
| Configuration Management | [Install the Configuration Management feature](/docs/dg/dev/integrate-and-configure/integrate-configuration-feature.html) |

## Install manually

### 1. Install the required modules

Install the required modules using Composer:

```bash
composer require spryker-eco/google-analytics:"^2.0.0" \
    spryker/category:"^5.28.0" \
    spryker/configuration:"^1.12.0" \
    spryker/product-cart-connector:"^4.17.0" \
    spryker/product-category:"^4.37.2" \
    spryker/sales-product-connector:"^1.12.0" \
    spryker-shop/shop-ui:"^2.10.0" \
    spryker-shop/traceable-event-widget:"^1.5.2" \
    --update-with-dependencies
```

The storefront modules provide the product information and product list tracking markers required by the events.

If a module does not meet its minimum required version, the application continues to work, but tracking events on the
corresponding pages might not be sent or might contain incomplete product information.

Update the storefront modules used in your project to the required versions. Exclude modules that are not installed in
your project from the following command:

```bash
# Update the storefront modules installed in your project.
# Remove packages that are not installed in your project.

composer update spryker-shop/cart-page spryker-shop/cart-reorder-page spryker-shop/catalog-page \
    spryker-shop/checkout-page spryker-shop/cms-content-widget-product-connector \
    spryker-shop/cms-content-widget-product-set-connector spryker-shop/configurable-bundle-page \
    spryker-shop/configurable-bundle-widget spryker-shop/content-product-set-widget spryker-shop/content-product-widget \
    spryker-shop/customer-page spryker-shop/discount-promotion-widget spryker-shop/product-alternative-widget \
    spryker-shop/product-comparison-page spryker-shop/product-detail-page spryker-shop/product-new-page \
    spryker-shop/product-relation-widget spryker-shop/product-replacement-for-widget spryker-shop/product-search-widget \
    spryker-shop/product-set-detail-page spryker-shop/product-set-widget spryker-shop/quick-order-page \
    spryker-shop/quote-request-page spryker-shop/shopping-list-page spryker-shop/wishlist-page \
    --with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following packages have been installed with the required versions:

| PACKAGE | VERSION |
| --- | --- |
| spryker-eco/google-analytics | ^2.0.0 |
| spryker/configuration | ^1.12.0 |
| spryker/product-cart-connector | ^4.17.0 |
| spryker/product-category | ^4.37.2 |
| spryker/sales-product-connector | ^1.12.0 |
| spryker-shop/shop-ui | ^2.10.0 |
| spryker/category | ^5.28.0 |
| spryker/product-category-storage | ^2.14.0 |
| spryker/product-storage | ^1.59.0 |
| spryker-shop/traceable-event-widget | ^1.5.2 |

Make sure the storefront modules your project uses have at least the following versions; a module the project does not install, for example `spryker-shop/product-comparison-page`, is not needed:

| PACKAGE | VERSION |
| --- | --- |
| spryker-shop/cart-page | ^3.63.0 \|\| ^4.0.0 |
| spryker-shop/cart-reorder-page | ^1.2.1 |
| spryker-shop/catalog-page | ^1.38.0 |
| spryker-shop/checkout-page | ^3.44.0 |
| spryker-shop/cms-content-widget-product-connector | ^1.4.0 |
| spryker-shop/cms-content-widget-product-set-connector | ^1.5.0 |
| spryker-shop/configurable-bundle-page | ^1.6.0 |
| spryker-shop/configurable-bundle-widget | ^1.11.0 |
| spryker-shop/content-product-set-widget | ^1.7.0 |
| spryker-shop/content-product-widget | ^1.6.0 |
| spryker-shop/customer-page | ^2.93.0 |
| spryker-shop/discount-promotion-widget | ^3.9.0 |
| spryker-shop/product-alternative-widget | ^1.8.0 |
| spryker-shop/product-comparison-page | ^1.2.0 |
| spryker-shop/product-detail-page | ^3.34.0 |
| spryker-shop/product-new-page | ^1.6.0 |
| spryker-shop/product-relation-widget | ^1.6.0 |
| spryker-shop/product-replacement-for-widget | ^1.9.0 |
| spryker-shop/product-search-widget | ^3.10.0 |
| spryker-shop/product-set-detail-page | ^1.13.0 |
| spryker-shop/product-set-widget | ^1.12.0 |
| spryker-shop/quick-order-page | ^4.17.0 |
| spryker-shop/quote-request-page | ^3.10.0 |
| spryker-shop/shopping-list-page | ^1.13.0 |
| spryker-shop/wishlist-page | ^1.16.0 |


Suggested:
```markdown
To verify the installed package versions, run:

```bash
composer show
```

{% endinfo_block %}

### 2. Set up transfer objects

The updated modules use new transfer properties, and the Back Office and the storefront fail until they are generated. Generate the transfer objects before you continue:

```bash
vendor/bin/console transfer:generate
```

### 3. Add translations

The Back Office translations of `spryker-eco/google-analytics` are collected only when the project collects the translations of
the `spryker-eco` modules. If `getCoreTranslationFilePathPatterns()` of your project's `TranslatorConfig` doesn't add the
`spryker-eco` pattern yet, add it:

**src/Pyz/Zed/Translator/TranslatorConfig.php**

```php
<?php

namespace Pyz\Zed\Translator;

use Spryker\Zed\Translator\TranslatorConfig as SprykerTranslatorConfig;

class TranslatorConfig extends SprykerTranslatorConfig
{
    /**
     * @return array<string>
     */
    public function getCoreTranslationFilePathPatterns(): array
    {
        $coreTranslationFilePathPatterns = parent::getCoreTranslationFilePathPatterns();
        $coreTranslationFilePathPatterns[] = APPLICATION_VENDOR_DIR . '/spryker-eco/*/data/translation/Zed/[a-z][a-z]_[A-Z][A-Z].csv';

        return $coreTranslationFilePathPatterns;
    }
}
```

Regenerate the Zed translator cache to pick up the Back Office translations shipped by `spryker-eco/google-analytics` and
`spryker-shop/traceable-event-widget`:

```bash
vendor/bin/console translator:generate-cache
```

{% info_block warningBox "Verification" %}

1. In the Back Office, change the user locale to `de_DE`.
2. Go to **Configuration** > **Integrations** > **Google Analytics**.
3. Verify that the event groups and their settings are displayed in German.

{% endinfo_block %}

### 4. Build the frontend

The updated modules bring newer frontend builders. Install the frontend dependencies, which also regenerates the TypeScript
configuration of the builders, and rebuild the Yves and Zed frontends:

```bash
npm install
npm run yves
npm run zed
```

If a build reports a package that cannot be found, for example `Cannot find package 'autoprefixer'`, the package is installed for
one module only. Run `npm dedupe` to install it for all modules, and build again.

The storefront verifications of the following steps need the rebuilt assets: until then, the storefront runs without the tracking
consent component of `spryker-shop/traceable-event-widget` and sends no events.

{% info_block warningBox "Verification" %}

Make sure `npm run yves` and `npm run zed` finish with `compiled successfully`.

{% endinfo_block %}

### 5. Set up configuration

#### 5.1. Synchronize the Back Office settings

The modules ship their Back Office settings as configuration schemas. Synchronize them:

```bash
vendor/bin/console configuration:sync
```

The settings are under **Configuration** > **Integrations**:

| TAB | GROUP | SETTINGS |
| --- | --- | --- |
| **Google Analytics** | **Storefront Tracking** | **Measurement ID**: the GA4 web stream ID, for example `G-XXXXXXXXXX`. |
| **Google Analytics** | **Data API Connection** | **Property ID** and **Service Account Credentials JSON**, for the Back Office search statistics. |
| **Google Analytics** | **Product Events** | **View Item**, **View Item List**, **Select Item**, **Search**. |
| **Google Analytics** | **Cart Events** | **Add to Cart**, **Remove from Cart**, **View Cart**. |
| **Google Analytics** | **Customer List Events** | **Add to Wishlist**. |
| **Google Analytics** | **Checkout Events** | **Begin Checkout**, **Add Shipping Info**, **Add Payment Info**, **Purchase**. |
| **Consent Management** | **Storefront Tracking** | **Track Only After Shopper Consent**: tracking starts only after the shopper's consent from the shop's consent management platform. |

![Google Analytics integration settings showing the Storefront Tracking and Data API Connection sections in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/google-analytics-settings.png)

Every event is switched off by default, so the update tracks nothing new until an event is switched on. The events, the
**Measurement ID**, and **Track Only After Shopper Consent** can be set globally or per store. The **Data API Connection** settings are global.

{% info_block infoBox "Upgrading from spryker-eco/google-analytics 1.4.0" %}

The Back Office configuration key `search_event_ebabled` has been renamed to `search_event_enabled`.

After the upgrade, the application no longer reads values stored under the old key. As a result, the **Search** event is
disabled until you enable it again using the new configuration key. Before the upgrade, note in the Back Office where **Search** is on:
globally or for which stores. After `configuration:sync`, go to **Configuration** > **Integrations** > **Google Analytics** >
**Product Events** and switch on **Search** again for the same scopes.

Google Analytics starts only after the shopper's consent, and **Track Only After Shopper Consent** is on by default. Until you
[connect the consent management platform](#connect-the-consent-management-platform), the storefront sends no page views and no
events to GA4, and Search Statistics receives no new data.

After the upgrade, GA4 reports and audiences that filter on a page URL query parameter other than the campaign ones, for example
`q` or `sort`, receive no values for it. To keep a parameter, see
[Optional: keep more page URL query parameters](#optional-keep-more-page-url-query-parameters).

{% endinfo_block %}

{% info_block warningBox "Verification" %}

1. In the Back Office, go to **Configuration** > **Integrations** > **Google Analytics**.
2. Make sure the **Product Events**, **Cart Events**, **Customer List Events** and **Checkout Events** groups are displayed, with every event switched off.
3. Go to **Configuration** > **Integrations** > **Consent Management** and make sure **Track Only After Shopper Consent** is displayed in **Storefront Tracking**.

{% endinfo_block %}

#### 5.2. Set the Measurement ID

The storefront sends events to the GA4 web data stream associated with your Measurement ID.

To find your Measurement ID, follow the instructions in [Find your Measurement ID](https://support.google.com/analytics/answer/9539598)
in the Google Analytics Help Center.

In the Back Office, go to **Configuration** > **Integrations** > **Google Analytics**, and in **Storefront Tracking**, set the **Measurement ID**, for example `G-XXXXXXXXXX`.

{% info_block warningBox "Verification" %}

Open the storefront and make sure the page loads `googletagmanager.com/gtag/js` with your Measurement ID. **Track Only After Shopper Consent** is on by default: until you [connect the consent management platform](#connect-the-consent-management-platform), the storefront loads no Google Analytics. To verify this step and the following steps before that, grant the consent in the browser console and reload the page: `document.cookie = 'trackingConsent=statistics; path=/'`.

{% endinfo_block %}

#### 5.3. Optional: keep more page URL query parameters

gtag sends the page URL and the referrer URL with every hit. The module sends them with the campaign query parameters only
(`utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `utm_id`, `utm_source_platform`, `utm_creative_format`,
`utm_marketing_tactic`, `gclid`, `gbraid`, `wbraid`, `dclid`, `_gl`), as other parameters can carry personal data. To keep more
parameters, register `GoogleAnalyticsWidget` (see [Register the global widgets](#register-the-global-widgets)) and extend the
module config. Return only parameters that never carry personal data.

| CONFIGURATION | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| GoogleAnalyticsConfig::getAdditionalPageUrlQueryParameters() | Returns the query parameters gtag keeps in the page URLs besides the campaign parameters. | Pyz\Yves\GoogleAnalytics |

**src/Pyz/Yves/GoogleAnalytics/GoogleAnalyticsConfig.php**

```php
<?php

/**
 * This file is part of the Spryker Commerce OS.
 * For full license information, please view the LICENSE file that was distributed with this source code.
 */

declare(strict_types = 1);

namespace Pyz\Yves\GoogleAnalytics;

use SprykerEco\Yves\GoogleAnalytics\GoogleAnalyticsConfig as SprykerEcoGoogleAnalyticsConfig;

class GoogleAnalyticsConfig extends SprykerEcoGoogleAnalyticsConfig
{
    /**
     * @return list<string>
     */
    public function getAdditionalPageUrlQueryParameters(): array
    {
        return ['sort'];
    }
}
```

{% info_block warningBox "Verification" %}

Open a catalog page with `?sort=price_asc` in the storefront and make sure the `page_view` hit to `google-analytics.com/g/collect`
carries `sort` in its `dl` parameter, while a parameter that is not listed, for example `q`, is left out.

{% endinfo_block %}

### 6. Set up behavior

The verifications in this step check the requests the storefront sends to Google Analytics, so they need the Measurement ID from
[Set the Measurement ID](#set-the-measurement-id). **Track Only After Shopper Consent** is on by default, so no requests are sent
without the shopper's consent. Until you [connect the consent management platform](#connect-the-consent-management-platform), grant
the consent in the browser console and reload the page: `document.cookie = 'trackingConsent=statistics; path=/'`.

#### 6.1. Expand cart items with the product data of the events

The events report a product by its abstract SKU and name, with its brand, variant, and category path. `ProductCartPlugin`, which every project with a cart registers, sets the abstract SKU, `abstractName`, `brand`, and `selectedVariantAttributes` on the cart items. Register the category path expander after `ProductCartPlugin` in `getExpanderPlugins()`. With Order Amendment, which requires `spryker/cart` 7.14.0 or later, register it also in `getExpanderPluginsForOrderAmendment()`, and in `getExpanderPluginsForOrderAmendmentAsync()` if your project fills it:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CategoryPathItemExpanderPlugin | Adds the category names of the product to the cart items. | `ProductCartPlugin` | Spryker\Zed\ProductCategory\Communication\Plugin\Cart |

**src/Pyz/Zed/Cart/CartDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Cart;

use Spryker\Zed\Cart\CartDependencyProvider as SprykerCartDependencyProvider;
use Spryker\Zed\Kernel\Container;
use Spryker\Zed\ProductCartConnector\Communication\Plugin\ProductCartPlugin;
use Spryker\Zed\ProductCategory\Communication\Plugin\Cart\CategoryPathItemExpanderPlugin;

class CartDependencyProvider extends SprykerCartDependencyProvider
{
    /**
     * @param \Spryker\Zed\Kernel\Container $container
     *
     * @return array<\Spryker\Zed\CartExtension\Dependency\Plugin\ItemExpanderPluginInterface>
     */
    protected function getExpanderPlugins(Container $container): array
    {
        return [
            new ProductCartPlugin(),
            new CategoryPathItemExpanderPlugin(),
        ];
    }

    /**
     * @param \Spryker\Zed\Kernel\Container $container
     *
     * @return array<\Spryker\Zed\CartExtension\Dependency\Plugin\ItemExpanderPluginInterface>
     */
    protected function getExpanderPluginsForOrderAmendment(Container $container): array
    {
        return [
            new ProductCartPlugin(),
            new CategoryPathItemExpanderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

1. In the Back Office, switch on the **View Cart** event.
2. Add a product with a brand and a category to the cart. For example, in the B2B Marketplace demo shop, log in as `sonia@acme.com`, who may add products to the cart, and add the **EUROKRAFT pallet lift truck with QuickLift, blue - wheels polyurethane - fork length 900 mm** from **Transport** > **Lift Carts**.
3. Open the browser developer tools, and on the **Network** tab, filter the requests by `collect`.
4. Open the cart page with the cart link in the header, and select the request that contains `en=view_cart`. In its payload, the `pr1` value describes the cart item. For the example product, make sure it contains the following:
    - `idM1014629`: the SKU of the product, not of its variant.
    - `nmEUROKRAFT pallet lift truck with QuickLift, blue - wheels polyurethane`: the product name, without the variant's "fork length 900 mm".
    - `brEUROKRAFT`: the brand.
    - `caTransport` and `c2Lift Carts`: the categories, top level first.

To check the events in Google Analytics instead, see [Monitor events with DebugView](https://support.google.com/analytics/answer/7201382) in the Google Analytics Help Center.

{% endinfo_block %}

#### 6.2. Expand order items for reordering

The order details page in the customer account sends no event of its own. When the customer clicks **Reorder all** or **Reorder
selected items** there, the storefront sends `add_to_cart` with the products of the order, read from the order items. The events
take the abstract SKU and the product ID of each item from `ProductIdOrderItemExpanderPlugin`, which every project with orders
registers and which sets the abstract SKU since `spryker/sales-product-connector` 1.12.0. Register the order item expander that
adds the variant of each product:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| SelectedVariantAttributesOrderItemExpanderPlugin | Adds the variant attributes to the order items. | None | Spryker\Zed\SalesProductConnector\Communication\Plugin\Sales |

**src/Pyz/Zed/Sales/SalesDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Sales;

use Spryker\Zed\Sales\SalesDependencyProvider as SprykerSalesDependencyProvider;
use Spryker\Zed\SalesProductConnector\Communication\Plugin\Sales\ProductIdOrderItemExpanderPlugin;
use Spryker\Zed\SalesProductConnector\Communication\Plugin\Sales\SelectedVariantAttributesOrderItemExpanderPlugin;

class SalesDependencyProvider extends SprykerSalesDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\SalesExtension\Dependency\Plugin\OrderItemExpanderPluginInterface>
     */
    protected function getOrderItemExpanderPlugins(): array
    {
        return [
            new ProductIdOrderItemExpanderPlugin(),
            new SelectedVariantAttributesOrderItemExpanderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

1. In the Back Office, switch on the **Add to Cart** event.
2. In the storefront, place an order with a product that has variants.
3. Open the browser developer tools, and on the **Network** tab, filter the requests by `collect`.
4. In the customer account, open the order on the order details page and click **Reorder all**.
5. Select the request that contains `en=add_to_cart` and make sure its `pr1` value contains the following:
    - `id` followed by the SKU of the product, not of its variant.
    - `va` followed by the variant, for example `va50 mm` for **Temperature Sensor PT100 (50 mm)** in the B2B Marketplace demo shop.
6. Open the order again, select one product, and click **Reorder selected items**. Make sure a new `add_to_cart` request is sent with only the selected product.

{% endinfo_block %}

#### 6.3. Register the global widgets

All tracking depends on `TraceableEventWidget`: without it, no page builds its tracking data and no event is sent, and nothing reports an error. Register it if your project does not register it yet. `ProductTrackingDetailsWidget` adds the product name, brand, variant, and categories to product lists that render without them, for example search results. `GoogleAnalyticsWidget` is optional: register it when your project's `GoogleAnalyticsConfig` changes a default, for example to [keep more page URL query parameters](#optional-keep-more-page-url-query-parameters), to report coupon codes with `isCouponReported()`, or to change the price precision or the personal data page paths.

| WIDGET | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| TraceableEventWidget | Renders the traceable events orchestrator and enables the tracking data of the storefront pages. |  | SprykerShop\Yves\TraceableEventWidget\Widget |
| ProductTrackingDetailsWidget | Renders the tracking details of list products. | `TraceableEventWidget` | SprykerShop\Yves\TraceableEventWidget\Widget |
| GoogleAnalyticsWidget | Optional: passes the project config to the Google Analytics adapter. |  | SprykerEco\Yves\GoogleAnalytics\Widget |

**src/Pyz/Yves/ShopApplication/ShopApplicationDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\ShopApplication;

use SprykerEco\Yves\GoogleAnalytics\Widget\GoogleAnalyticsWidget;
use SprykerShop\Yves\ShopApplication\ShopApplicationDependencyProvider as SprykerShopApplicationDependencyProvider;
use SprykerShop\Yves\TraceableEventWidget\Widget\ProductTrackingDetailsWidget;
use SprykerShop\Yves\TraceableEventWidget\Widget\TraceableEventWidget;

class ShopApplicationDependencyProvider extends SprykerShopApplicationDependencyProvider
{
    /**
     * @return array<string>
     */
    protected function getGlobalWidgets(): array
    {
        return [
            TraceableEventWidget::class,
            ProductTrackingDetailsWidget::class,
            GoogleAnalyticsWidget::class,
        ];
    }
}
```

{% info_block warningBox "Verification" %}

1. In the Back Office, switch on the **View Item List** event.
2. Open a catalog page in the storefront and make sure the page contains the `traceable-events-orchestrator` and `traceable-events-google-analytics` elements.
3. Make sure a `view_item_list` hit is sent to `google-analytics.com/g/collect`, with the abstract name and brand of the products. If your project overrides the catalog page template, this hit is sent only after you [adjust the project template overrides](#adjust-the-project-template-overrides).

{% endinfo_block %}

{% info_block infoBox "Cart changes and the cart mode" %}

With `spryker-shop/cart-page` 4.0.0 or later, the cart page is always async: `add_to_cart` and `remove_from_cart` for changes made
on the cart page are sent after the cart confirmed the change, with the quantity that actually changed. With cart-page 3.x, this
needs the cart async mode, enabled by `CartPageConfig::IS_CART_ACTIONS_ASYNC_MODE_ENABLED`. Without it, the events are sent when
the form is submitted, including changes the cart rejects.

{% endinfo_block %}

#### 6.4. Connect the consent management platform

When **Track Only After Shopper Consent** is enabled, Google Analytics starts tracking only after the shopper grants the
`statistics` consent purpose.

Until consent is granted, the storefront does not request `gtag.js`, write the `_ga` cookie, or send tracking events. Spryker provides the consent integration hook, but not the consent management mechanism itself.

You must connect your project's consent management platform (CMP) to the `traceable-events-consent` component provided by
`spryker-shop/traceable-event-widget`.

The component maps each consent purpose, `statistics`, `marketing`, and `preferences`, to a consent category of the CMP, and grants
a purpose when the shopper granted its category. Connect the CMP in one of the following ways.

**Option 1: The CMP writes a consent cookie.** By default, the component reads the granted categories from the `trackingConsent`
cookie, comma separated, for example `trackingConsent=statistics,marketing`. If your CMP can write the shopper's choice into such a
cookie, have it also report the change, so that tracking starts or stops on the same page:

```js
document.cookie = 'trackingConsent=statistics; path=/; max-age=31536000; SameSite=Lax';
document.dispatchEvent(new Event('traceable-events-consent-change'));
```

**Option 2: The component reads the CMP.** If your CMP reports consent through its own JavaScript API, override the component. The
following example connects an imagined CMP, Acme Consent, which reports the granted categories with
`window.acmeConsent.getGrantedCategories()` and dispatches the `acme-consent:change` event on every change. Its categories are
`analytics`, `advertising`, and `personalization`.

**src/Pyz/Yves/TraceableEventWidget/Theme/default/components/molecules/traceable-events-consent/index.ts**

```ts
import register from 'ShopUi/app/registry';
export default register(
    'traceable-events-consent',
    () =>
        import(
            /* webpackMode: "lazy" */
            /* webpackChunkName: "traceable-events-consent" */
            './traceable-events-consent'
        ),
);
```

**src/Pyz/Yves/TraceableEventWidget/Theme/default/components/molecules/traceable-events-consent/traceable-events-consent.ts**

```ts
import TraceableEventsConsentCore from 'TraceableEventWidget/components/molecules/traceable-events-consent/traceable-events-consent';
import {
    CONSENT_PURPOSE_MARKETING,
    CONSENT_PURPOSE_PREFERENCES,
    CONSENT_PURPOSE_STATISTICS,
} from 'TraceableEventWidget/components/molecules/traceable-events-consent/consent-purposes';

declare global {
    interface Window {
        acmeConsent?: { getGrantedCategories: () => string[] };
    }
}

// The categories of the CMP for the consent purposes of the storefront.
const ACME_CATEGORIES_BY_PURPOSE: Readonly<Record<string, string>> = {
    [CONSENT_PURPOSE_STATISTICS]: 'analytics',
    [CONSENT_PURPOSE_MARKETING]: 'advertising',
    [CONSENT_PURPOSE_PREFERENCES]: 'personalization',
};

export default class TraceableEventsConsent extends TraceableEventsConsentCore {
    // Reports the consent stored before the page loaded, and every later change of the shopper.
    protected init(): void {
        document.addEventListener('acme-consent:change', () => this.notifyConsentChange());
        this.notifyConsentChange();
    }

    // Nothing is granted while the CMP is not loaded, for example when a content blocker stops it.
    protected isCategoryGranted(category: string): boolean {
        return window.acmeConsent?.getGrantedCategories().includes(category) ?? false;
    }

    protected get categoriesByPurpose(): Readonly<Record<string, string>> {
        return ACME_CATEGORIES_BY_PURPOSE;
    }
}
```

Rebuild the storefront assets:

```bash
npm run yves
```

{% info_block warningBox "Verification" %}

1. In the Back Office, make sure **Track Only After Shopper Consent** is on, which is the default.
2. Open the storefront in a new private window and make sure no request to `googletagmanager.com/gtag/js` is sent and no `_ga` cookie is written.
3. In the cookie banner of your CMP, accept the analytics cookies and make sure `gtag.js` loads and a `page_view` hit is sent.
4. Withdraw the consent and make sure no further hits are sent.

{% endinfo_block %}

### 7) Adjust the project template overrides

The core storefront templates already contain the tracking markup, so a project that uses them needs no change. A project template stored at the same path as a core template overrides the core template.

If your project template extends the core template, it does not automatically include the tracking markup from the blocks
that it overrides. If it replaces the core template entirely, it does not include any of the original tracking markup. Without the markup, nothing fails, but the events of that page are not sent
or lack product data.

If your project renders one of these product lists or rows with a template of its own, at a path that does not override a core
template, add the same markup to that template too. For example, the B2B Marketplace demo shop renders the rows of a shopping list
with its own `shopping-list-table` molecule.

1. Find the overrides in your project. The templates are under `src/Pyz/Yves/<MODULE>/Theme/default/`, where the module is the
   package name in camel case, for example `src/Pyz/Yves/CatalogPage/Theme/default/templates/page-layout-catalog/page-layout-catalog.twig`
   for `spryker-shop/catalog-page`.

    | PACKAGE | TEMPLATE | AFFECTED EVENTS | WHAT TO ADD |
    | --- | --- | --- | --- |
    | `spryker-shop/catalog-page` | `templates/page-layout-catalog/page-layout-catalog.twig` | `view_item_list`, `select_item` on catalog and search pages | List markers on the product grid; `ProductTrackingDetailsWidget`. |
    | `spryker-shop/content-product-widget` | `views/cms-product-abstract-list/cms-product-abstract-list.twig`<br>`views/cms-product-abstract-list-alternative/cms-product-abstract-list-alternative.twig` | `view_item_list`, `select_item` for CMS product lists | `contentKey` in `data`; list markers with the ID `cms_product_list_<content key>`; `ProductTrackingDetailsWidget`. |
    | Package | Template | Affected events | Required changes |
| --- | --- | --- | --- |
| `spryker-shop/cms-content-widget-product-connector` | `views/cms-product/cms-product.twig` | `view_item_list`, `select_item` for CMS product carousels | Add list markers around the carousel and register `ProductTrackingDetailsWidget`. |
    | `spryker-shop/product-alternative-widget`<br>`spryker-shop/product-replacement-for-widget`<br>`spryker-shop/product-relation-widget` | `views/product-alternative-list/product-alternative-list.twig`<br>`views/product-replacement-for-list/product-replacement-for-list.twig`<br>`templates/similar-products/similar-products.twig` | `view_item_list`, `select_item` for alternatives, replacements, and similar products | List markers around the list; `ProductTrackingDetailsWidget`. |
    | `spryker-shop/cms-content-widget-product-set-connector`<br>`spryker-shop/content-product-set-widget`<br>`spryker-shop/product-set-detail-page` | `_product-set/product-set-cms-content-widget.twig`<br>`views/content-product-set/content-product-set.twig`<br>`views/content-product-set-alternative/content-product-set-alternative.twig`<br>`views/set-detail/set-detail.twig` | `add_to_cart` for product sets | `ProductTrackingDetailsWidget` for the products of the set. |
    | `spryker-shop/cart-page` | `components/molecules/product-cart-item/product-cart-item.twig` | `add_to_cart`, `remove_from_cart` on the cart page | The `tracking-details` attribute of the cart item. |
    | `spryker-shop/cart-page` | `templates/page-layout-cart/page-layout-cart.twig` | `view_cart`; `add_to_cart` and `remove_from_cart` on the cart page | The `cartItemsChange` block with the `cart-items-change` molecule; in the `eventTracker` block, the `CART_ITEMS_CHANGE` event and the `cartProducts` data. Remove a project `ADD_TO_CART` trigger of the quick add form: the core template reports the cart changes itself, so a copy reports an addition twice. |
    | `spryker-shop/checkout-page` | `templates/page-layout-order-submitted/page-layout-order-submitted.twig` | `purchase` | The `purchase` and `purchaseProducts` data of the order confirmation page. |
    | `spryker-shop/customer-page` | `components/molecules/order-detail-table/order-detail-table.twig`<br>`views/order-detail/order-detail.twig` | `add_to_cart` for **Reorder all** and **Reorder selected items** | The `tracking-details` attribute of the order items and `ProductTrackingDetailsWidget`; the `ADD_TO_CART` event in the `eventTracker` block. |
    | `spryker-shop/shopping-list-page` | `components/molecules/shopping-list/shopping-list.twig`<br>`views/shopping-list/shopping-list.twig` | `add_to_cart` from shopping lists | The `tracking-details` attribute of the rows; `ProductTrackingDetailsWidget`; the `ADD_TO_CART` triggers of the add-to-cart buttons. |
    | `spryker-shop/quick-order-page` | `components/molecules/quick-order-row-partial/quick-order-row-partial.twig` | `add_to_cart` from the quick order page | The `tracking-details` attribute of the row. |
    | `spryker-shop/configurable-bundle-widget` | `components/molecules/configured-bundle/configured-bundle.twig` | `remove_from_cart` and quantity changes of configured bundles on the cart page | The component JS class name in the `extraClass` block and the `tracking-details` attribute of the bundle items. |
    | `spryker-shop/shop-ui` | `components/molecules/product-item/product-item.twig` | Name, brand, variant, and categories of every product card event | The tracking fields of the product card. |
    | `spryker-shop/product-detail-page` | `views/pdp/pdp.twig` | `view_item`, `add_to_cart`, `add_to_wishlist` | The `eventTracker` block; `ProductTrackingDetailsWidget` for the product. |
    | `spryker-shop/checkout-page` | `templates/page-layout-checkout/page-layout-checkout.twig` | `begin_checkout`, `add_shipping_info`, `add_payment_info` | The `eventTracker` block. |
    | `spryker-shop/wishlist-page` | `components/molecules/wishlist-detail-table/wishlist-detail-table.twig`<br>`views/wishlist-detail/wishlist-detail.twig` | `add_to_cart` from a wishlist | The `tracking-details` attribute of the rows; the `ADD_TO_CART` event in the `eventTracker` block. |
    | `spryker-shop/quote-request-page` | `views/quote-request-details/quote-request-details.twig` | `add_to_cart` when a quote request is converted to a cart | The `eventTracker` block. |
    | `spryker-shop/configurable-bundle-page` | `views/summary/summary.twig` | `add_to_cart` of a configured bundle | The `ADD_TO_CART` event in the `eventTracker` block. |
    | `spryker-shop/quick-order-page` | `views/quick-order/quick-order.twig`<br>`components/molecules/quick-order-rows/quick-order-rows.twig`<br>`views/quick-order-row-async/quick-order-row-async.twig` | `add_to_cart` from the quick order page | The `eventTracker` block of the page; `ProductTrackingDetailsWidget` for the rows. |
    | `spryker-shop/cart-reorder-page` | `views/cart-reorder/cart-reorder.twig` | `add_to_cart` for **Reorder all** | The `js-cart-reorder-all` class of the **Reorder all** button. |
    | `spryker-shop/product-relation-widget` | `views/pdp-similar-products-carousel/pdp-similar-products-carousel.twig`<br>`views/cart-similar-products-carousel/cart-similar-products-carousel.twig` | `view_item_list`, `select_item` for similar products and the up-selling products of the cart | `itemListId` and `itemListName` in `data`. |
    | `spryker-shop/discount-promotion-widget` | `views/cart-discount-promotion-products-list/cart-discount-promotion-products-list.twig` | `view_item_list`, `select_item` for promotional products | List markers with the ID `discount_promotion_<promotion ID>`; `ProductTrackingDetailsWidget`. |
    | `spryker-shop/cms-content-widget-product-connector` | `views/cms-product-group/cms-product-group.twig` | `view_item_list`, `select_item` for CMS product groups | List markers around the products; `ProductTrackingDetailsWidget`. |
    | `spryker-shop/product-new-page` | `views/new-product/new-product.twig` | `view_item_list`, `select_item` for new products | `itemListId` and `itemListName` in `data`. |
    | `spryker-shop/product-set-widget` | `components/organisms/product-set-cms-content/product-set-cms-content.twig` | `add_to_cart` for product sets on CMS pages | The `tracking-products` attribute of the add-to-cart button. |
    | `spryker-shop/product-comparison-page`<br>`spryker-shop/product-search-widget` | `views/product-comparison/product-comparison.twig`<br>`views/product-concrete-search-list/product-concrete-search-list.twig` | Product fields of the product card events | `ProductTrackingDetailsWidget`. |
    | `spryker-shop/shop-ui` | `templates/page-layout-main/page-layout-main.twig` | All events | The `traceable-events-google-analytics` molecule of `GoogleAnalytics` and the `traceable-item-list-view-tracker` molecule; in the `eventTracker` block, the `ITEM_LIST_VIEW` event, the `ADD_TO_CART` triggers, the list data of `PRODUCT_CLICK`, and the `CHECKOUT_START` event. |

2. For each overridden template, compare your project template with the corresponding core template in the installed module.
   For example, run:

    ```bash
    diff vendor/spryker-shop/catalog-page/src/SprykerShop/Yves/CatalogPage/Theme/default/templates/page-layout-catalog/page-layout-catalog.twig \
        src/Pyz/Yves/CatalogPage/Theme/default/templates/page-layout-catalog/page-layout-catalog.twig
    ```

3. Copy the tracking markup from the core template into the override. The changes follow four patterns:

    - **List markers**: the element around the product cards of a list carries the list ID and name. Use constant English values, as a translated title would split the list by locale in the GA4 reports:

        ```twig
        {% raw %}<div class="grid" data-item-list-id="product_alternatives" data-item-list-name="Product alternatives">
            {% for product in data.products %} ... {% endfor %}
        </div>{% endraw %}
        ```

    - **Product tracking details**: next to a list, the widget renders the product name, brand, and categories that the product cards do not carry:

        ```twig
        {% raw %}{% widget 'ProductTrackingDetailsWidget' args [data.products] only %}{% endwidget %}{% endraw %}
        ```

    - **Tracking details of a row**: a cart item, order item, shopping list row, or quick order row carries its product in the `tracking-details` attribute, built by the `tracking-details` model of ShopUi.

    - **Event configuration**: A page's `eventTracker` block defines the events, triggers, and page data used for tracking.
  The block ends with `{% raw %}{{ parent() }}{% endraw %}` to preserve the parent template's configuration.

  When copying the block, also copy the JavaScript classes referenced by its triggers.

{% info_block warningBox "Verification" %}

For each adjusted template, open its page in the storefront with every event switched on and make sure the affected event from the
table is sent with the product name and brand, for example `view_item_list` with the list ID on a catalog page, or `add_to_cart`
after **Reorder all** on the order details page.

{% endinfo_block %}

### 8) Verify the integration

Turn on the events you want to send to GA4. For the available events, see [Events](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking.html#events). For the Back Office procedure, see [Choose the tracked events](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking.html#choose-the-tracked-events).

{% info_block warningBox "Verification" %}

1. Turn on every event for a store, and reload the page until the **Waiting for synchronisation** badge disappears.
2. In that store's storefront, open a category page, open a product, add it to the cart, and place an order.
3. In DebugView for the configured GA4 property, verify that `view_item_list`, `select_item`, `view_item`, `add_to_cart`, `begin_checkout`, `add_shipping_info`, `add_payment_info`, and `purchase` appear. For instructions, see [Monitor events with DebugView](https://support.google.com/analytics/answer/7201382) in the Google Analytics Help Center.

{% endinfo_block %}

### 9) Optional: report by concrete product

The events send the concrete SKU as the custom item parameter `concrete_sku`. GA4 keeps it only for an item-scoped custom dimension.
Register it once per GA4 property as an item-scoped custom dimension with the item parameter `concrete_sku`, for example with the
dimension name `Concrete SKU`. For instructions, see [Create item-scoped custom dimensions](https://support.google.com/analytics/answer/14239695)
in the Google Analytics Help Center.

{% info_block warningBox "Verification" %}

After a day of tracking, make sure the `Concrete SKU` dimension can be added to an exploration with item metrics, for example
**Items added to cart**.

{% endinfo_block %}

## Set up Search Statistics

Search Statistics displays storefront search data from Google Analytics 4 (GA4) in the Back Office.

It uses the GA4 Data API to retrieve search terms and identify searches that return no results.

### 1) Enable the `protobuf` PHP extension

The GA4 Data API client includes a pure-PHP implementation of Protocol Buffers (protobuf). You can improve its performance
by enabling the native `protobuf` PHP extension.

The [spryker/php](https://hub.docker.com/r/spryker/php) Docker image includes this extension but does not enable it by default. If your deploy file enables `otel`, the extension is already loaded. Otherwise, add `protobuf` to the enabled extensions of the deploy file:

```yaml
image:
    tag: spryker/php:8.5
    php:
        enabled-extensions:
            - protobuf
```

This requires [Docker SDK 1.82](https://github.com/spryker/docker-sdk/releases/tag/1.82.0) or later.

Rebuild the images and restart the application:

```bash
docker/sdk boot your_deploy_file.yml && docker/sdk up
```

{% info_block warningBox "Verification" %}

Make sure the `protobuf` extension is loaded:

```bash
docker/sdk cli php --ri protobuf
```

The command returns the extension information, including its version, instead of `Extension 'protobuf' not present.`

{% endinfo_block %}

### 2. Configure navigation

To add **Search Statistics** to the Back Office navigation, update the `analytics` entry in `config/Zed/navigation.xml`.

Replace the existing `<analytics>` entry with the following configuration:

**config/Zed/navigation.xml**

```xml
<analytics>
    <label>Analytics</label>
    <title>Analytics</title>
    <icon>bar_chart_4_bars</icon>
    <pages>
        <analytics>
            <label>Analytics</label>
            <title>Analytics</title>
            <bundle>analytics-gui</bundle>
            <controller>analytics</controller>
            <action>index</action>
        </analytics>
        <google-analytics>
            <label>Search Statistics</label>
            <title>Search Statistics</title>
            <bundle>google-analytics</bundle>
            <controller>search-statistics</controller>
            <action>index</action>
        </google-analytics>
    </pages>
</analytics>
```

Generate the router and navigation caches:

```bash
vendor/bin/console router:cache:warm-up:backoffice
vendor/bin/console navigation:build-cache
```

{% info_block warningBox "Verification" %}

Log in to the Back Office and make sure **Analytics** > **Search Statistics** is displayed in the main navigation.

{% endinfo_block %}

### 4 Configure the GA4 Data API connection

Obtain the following parameters from Google:

- **Property ID**: see [GA4 Property ID](https://developers.google.com/analytics/devguides/reporting/data/v1/property-id) in the Google Analytics Data API documentation.
- **Service Account Credentials JSON**: see [Create and delete service account keys](https://cloud.google.com/iam/docs/keys-create-delete) in the Google Cloud documentation.

In the Back Office, go to **Configuration** > **Integrations** > **Google Analytics**.

Under **Data API Connection**:

1. Enter the GA4 **Property ID**.
2. Paste the complete JSON content of your Google Cloud service account key into **Service Account Credentials JSON**.

Search Statistics filters search data by store and locale. To enable these filters, create the following event-scoped custom
dimensions in your GA4 property:

- `store`
- `locale`

For instructions, see [Create event-scoped custom dimensions](https://support.google.com/analytics/answer/14239696)
in the Google Analytics Help Center.

### 4. Turn on the search events

In the Back Office, go to **Configuration** > **Integrations** > **Google Analytics** > **Product Events** and switch on **Search**. The storefront sends `search_results` and `zero_search_results` to GA4 only while this event is on.

{% info_block warningBox "Verification" %}

1. Open the storefront and perform a search that returns products.
2. In GA4 DebugView, verify that the `search_results` event appears for the configured property. For instructions, see
   [Monitor events with DebugView](https://support.google.com/analytics/answer/7201382) in the Google Analytics Help Center.
3. Wait for GA4 to process the event. Processing can take up to 48 hours.
4. In the Back Office, go to **Analytics** > **Search Statistics** and verify that the search term appears in the report.

{% endinfo_block %}
