---
title: Google Analytics Event Tracking
description: Send storefront e-commerce events to Google Analytics 4, from viewing product lists to placing orders. Configure event tracking globally or per store in the Back Office.
last_updated: Dec 11, 2026
template: concept-topic-template
related:
  - title: Install Google Analytics Event Tracking
    link: docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/install-google-analytics-event-tracking.html
  - title: Search Statistics
    link: docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html
  - title: Configuration Management feature
    link: docs/dg/dev/backend-development/configuration-management.html
---

Google Analytics Event Tracking sends storefront shopping activity to Google Analytics 4 (GA4). It tracks which products shoppers
view in product lists and product details pages, which products they add to or remove from their carts, how they progress through
checkout, and which purchases they complete.

These events help you analyze your shop's shopping funnel in reports such as **Purchase journey** and **Checkout journey**.
You can also identify which product lists, products, brands, and categories perform best.

In the Back Office, you can choose which events the storefront sends to GA4. Configure event tracking globally or separately
for each store without changing code or redeploying the application.

The storefront sends events through the Google tag (`gtag.js`). When consent is required, tracking starts only after the
shopper grants consent.

{% info_block warningBox "Legal compliance" %}

Enabling an event allows the storefront to send the related shopper behavior data to GA4. Before enabling an event, verify that
your cookie consent mechanism and privacy policy cover the data being collected. Obtain shopper consent where required by
applicable law.

{% endinfo_block %}

## Related developer guides

- [Install Google Analytics Event Tracking](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/install-google-analytics-event-tracking.html)

## Configure Google Analytics in the Back Office

You can find all settings in the Back Office under **Configuration** > **Integrations**.

You can configure each setting globally or separately for an individual store.

To configure a setting for all stores, select **Default (All Stores)** in the scope selector. To override the global setting
for a specific store, select that store, for example, **DE**.

### Connect the storefront to GA4

In the **Google Analytics** tab, under **Storefront Tracking**, enter the **Measurement ID** of your GA4 web data stream, for
example, `G-XXXXXXXXXX`.

To find your Measurement ID, see [Find your Measurement ID](https://support.google.com/analytics/answer/9539598) in the Google
Analytics Help Center.

The storefront loads the Google tag only when a Measurement ID is configured.

**Data API Connection** connects the Back Office to GA4 for [Search Statistics](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html).
Google Analytics Event Tracking does not require this connection.

![Google Analytics configuration settings in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/google-analytics-settings.png)

### Choose the tracked events

In **Event Tracking**, events are grouped by the stage of the shopping journey they represent: **Product Events**, **Cart
Events**, **Customer List Events**, and **Checkout Events**.

Each group displays the number of enabled events, for example, **1 of 3 on**.

To turn events on or off:

1. In the scope selector, select **Default (All Stores)** or a store.
2. Expand a group and select or clear the checkbox of an event. To turn all events of a group on or off at once, use the checkbox in
   the group header.
3. Click **Save Configuration**.

![Event settings in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/google-analytics-event-settings.png)

The storefront reads event settings from storage. After you save your changes, the Back Office displays a **Waiting for synchronisation**
badge next to the affected event and its group.

The storefront continues to use the previously saved settings until synchronization completes. After synchronization, the
storefront applies the updated settings.

All events are disabled by default. After a new installation or an upgrade, the storefront does not send any events until you
enable them.

### Require shopper consent

In the **Consent Management** tab, in **Storefront Tracking**, **Track Only After Shopper Consent** determines whether storefront tracking requires the shopper's consent.

When this setting is enabled, Google Analytics starts tracking only after the shopper accepts analytics cookies in your shop's
cookie banner. Before consent is granted, the storefront does not load the Google tag, write Google Analytics cookies, or send
events.

The storefront starts tracking on the page where the shopper grants consent. It does not report actions performed before
consent is granted.

If the shopper withdraws consent, the storefront immediately stops tracking.

Keep **Track Only After Shopper Consent** enabled in production environments. Disable it only in environments without real
shoppers, such as test environments.

![Consent Management settings in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/tracking-consent-settings.png)

## What the storefront tracks

### Events

The following table lists the events you can turn on, and when the storefront sends each of them.

| GROUP | SETTING | GA4 EVENT | SENT WHEN |
| --- | --- | --- | --- |
| Product Events | View Item List | `view_item_list` | The storefront displays a product card in a product list, and at least half of the card is visible. Each card is reported once per list and page. |
| Product Events | Select Item | `select_item` | The shopper clicks a product card in a product list. |
| Product Events | View Item | `view_item` | The shopper opens a product details page. |
| Product Events | Search | `search_results`, `zero_search_results` | The shopper searches, and the search returns products or no products. |
| Cart Events | Add to Cart | `add_to_cart` | The shopper adds products to the cart from a product details page, product card, shopping list, wishlist, quick order page, or by reordering a previous order. |
| Cart Events | Remove from Cart | `remove_from_cart` | The shopper removes products from the cart or lowers their quantity on the cart page. |
| Cart Events | View Cart | `view_cart` | The shopper opens a cart page containing at least one product. Reloading the page, using the browser's Back button, or returning to the cart after changing it does not trigger the event. |
| Customer List Events | Add to Wishlist | `add_to_wishlist` | The shopper adds a product to a wishlist. |
| Checkout Events | Begin Checkout | `begin_checkout` | The shopper starts the checkout. |
| Checkout Events | Add Shipping Info | `add_shipping_info` | The shopper confirms the shipment step. The event includes the chosen shipment methods. |
| Checkout Events | Add Payment Info | `add_payment_info` | The shopper confirms the payment step. The event includes the chosen payment method, never payment details. |
| Checkout Events | Purchase | `purchase` | The storefront displays the order confirmation page. The event includes the order reference, shipping costs, and taxes. The storefront reports the event once per order, including after a page reload. |

By default, the events do not include voucher codes. To report them, a developer enables coupon reporting in the project
configuration, see [Install Google Analytics Event Tracking](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/install-google-analytics-event-tracking.html#register-the-global-widgets).

### Product data in the events

Each event includes standardized product information. This information allows GA4 to identify products consistently
throughout the shopping journey:

| GA4 FIELD | VALUE |
| --- | --- |
| Item ID | The SKU of the product, the same for all its variants. |
| Item name | The name of the product, the same for all its variants. |
| Item brand | The brand of the product. |
| Item variant | The attribute values that distinguish the selected variant, for example, `Red / 64 GB`. |
| Item category, Item category 2 to 5 | The product's categories, ordered from the top-level category to the most specific category. For example, a product in **Transport** > **Lift Carts** has `Transport` as its item category and `Lift Carts` as its item category 2. |
| Price, Quantity | The unit price and the quantity of the action. |

To report on individual product variants, events also include the variant SKU in the custom item parameter `concrete_sku`.

To use this parameter in GA4 reports, register it as an item-scoped custom dimension. For instructions, see
[Create item-scoped custom dimensions](https://support.google.com/analytics/answer/14239695) in the Google Analytics Help
Center.

GA4 populates the dimension only for events collected after you register it.

The storefront reports a product bundle as a single product with its own SKU and price. It does not report the bundle's
individual products separately, preventing double-counting of revenue.

### Prices and event value

The price of a product depends on the event:

| EVENTS | PRICE |
| --- | --- |
| `view_item_list`, `select_item`, `view_item`, `add_to_wishlist` | The price shown on the product card or the product details page. |
| `view_cart`, `begin_checkout`, `add_shipping_info`, `add_payment_info` | The unit price after cart discounts, as displayed to the shopper. In gross price mode, the price includes tax. |
| `purchase` | The paid unit price without tax. Shipping and tax are sent as separate values of the event. |

All events except `view_item_list` and `select_item` include an event value in the shop's currency. The event value is the sum of each product's price multiplied by its quantity. Therefore, it follows the same pricing rules:

- **GA4 revenue differs from the order total**: The `purchase` event reports the value of ordered products excluding tax.
  To compare GA4 revenue with your shop's revenue, use the net total of the order items rather than the order's grand total.
- **Shoppers who are not allowed to see prices**: Their events are sent without a price and without a value. The events are still
  counted.
- **Products sold in measurement units**: A quantity such as 1.5 m is reported as a whole number of at least 1, while the event
  value uses the exact quantity.

### Product lists

The `view_item_list` and `select_item` events include the name of the list in which a product appears. This allows you to
compare the performance of different product lists.

Each product also includes its position in the list. For paginated lists, product positions continue across pages.

For example, if the first page contains 12 products and positions start at 0, the first product on page 2 has position 12.

The storefront reports the following lists:

| WHERE THE LIST IS SHOWN | LIST ID | LIST NAME |
| --- | --- | --- |
| Category page | `category_<category node ID>` | The name of the category in the shopper's language. |
| Search results page | `search_results` | Search results |
| New products page | `new_products` | New products |
| Product group of a CMS page | `cms_product_group` | Product group |
| Products of a CMS page | `cms_products` | Products |
| Product list content item | `cms_product_list_<content item key>` | Product list |
| Similar products on the product details page | `similar_products` | Similar products |
| Alternatives of a discontinued product | `product_alternatives` | Product alternatives |
| Products that the opened product replaces | `product_replacements` | Product replacements |
| Up-selling products on the cart page | `cart_upselling` | Cart upselling |
| Products of a discount promotion on the cart page | `discount_promotion_<promotion ID>` | The description of the discount from the Back Office. |

When you build reports on lists, consider the following:

- **Use list IDs for reporting**: List names are fixed English text, except for category names, which are sent in the shopper's
  language, and discount descriptions, which can change when a discount is edited. List IDs remain the same across languages.
- **IDs differ between environments**: The category node ID and the promotion ID are database IDs, so the same category or
  promotion can have another list ID in another environment. To recognize a category in a report, or to compare it across
  environments, use the list name, which is the category name. Because the name is sent in the shopper's language, a category
  appears under one name per language.
- **One list per CMS product block type**: Product groups of the same type on a CMS page are reported as one list. Product
  positions start at 0 in each group.

The storefront does not report product lists displayed in the following places. Therefore, it does not send `view_item_list` or
`select_item` events for these products:

- Product sets, the product comparison page, merchant offers, the slots of a configurable bundle, the quick order page, and the
  order and return pages.
- The items of the cart, of wishlists, and of shopping lists. They are the shopper's own products, not products offered for
  choice. The cart is reported with `view_cart`.
- The alternatives of a discontinued product on a wishlist page.

### Search events

[Search Statistics](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html)
uses the search events to generate reports. When **Search** is disabled, Search Statistics receives no new data for the
affected stores.

Both search events include the following parameters:

| PARAMETER | DESCRIPTION |
| --- | --- |
| `search_term` | The query the shopper entered. |
| `results_count` | The number of products the search returned. |
| `store` | The store in which the shopper searched, for example `DE`. |
| `locale` | The locale in which the shopper searched, for example `en_US`. |

### Personal data in page addresses

With every event, the Google tag sends the current page URL. To prevent personal data from being sent to GA4, the storefront
filters URL components that might contain personal information.

The storefront removes query parameters other than supported campaign parameters, such as `utm_source` and `gclid`. It also
removes personal names from URLs, such as wishlist names.

The storefront applies the same filtering to the previous page URL, which the Google tag sends as the referrer.

As a result, GA4 page reports cannot distinguish between pages of a paginated list, sort orders, or filters. However, the
product positions included in list events remain available.

GA4 site search reports also remain empty because they extract search terms from page URLs. Use the search events instead.

## Limitations

- **Data delay**: GA4 processes incoming events with a delay of up to 48 hours. To check events in real time, use
  [DebugView](https://support.google.com/analytics/answer/7201382).
- **No retroactive data**: Turning on an event does not recover the events that occurred while it was off.
- **Ad blockers and browser tracking protection**: Browsers that block the Google tag prevent the storefront from sending
  events to GA4. As a result, GA4 may underreport visits.
- **Browsers that block session storage**: The storefront temporarily stores product card clicks and completed checkout steps
  in the browser tab's session storage. It uses this information to send the corresponding events on the next page.

  If the browser blocks session storage, for example in some private browsing windows, the storefront may lose the
  `select_item`, `add_shipping_info`, and `add_payment_info` events. Reloading an order confirmation page may also cause the
  storefront to report the order again.

  The storefront also loses an event if the shopper closes the tab immediately after performing the action.
- **Add to Cart counts the shopper's action**: Outside the cart page, the storefront sends `add_to_cart` when the shopper
  clicks the add-to-cart button, before the shop confirms the addition.

  The event is still sent if the shop rejects the addition, for example, because the product is out of stock. Therefore, the
  reported number of additions can be higher than the number of products actually added to carts.
- **Cart page without asynchronous cart updates**: When the storefront reloads the cart page after every change, the tracking
  events are sent when the shopper submits the changes, even if the cart rejects them. For example, this can happen when the
  shopper enters a quantity that exceeds the available stock.

  Products added through the cart page's quick add form are reported using their SKU only, without their name, brand, or
  category.
- **Cart actions that are not tracked**: The following actions change the cart without triggering a tracking event:
  - Adding products from one or more shopping lists to the cart from the shopping lists overview page. Adding products from
    an individual shopping list page is tracked.
  - Reordering products from the order history list. Reordering from an order details page is tracked.
  - Converting a quote request into a cart in Agent Assist mode.
  - Adding a product to a shopping list. Only additions to wishlists are reported as `add_to_wishlist`.
  - Removing a product from a wishlist or shopping list.
  - Clearing or deleting a cart, for example, from the shopper's cart list. Removing products from the cart page is tracked
    as `remove_from_cart`.
