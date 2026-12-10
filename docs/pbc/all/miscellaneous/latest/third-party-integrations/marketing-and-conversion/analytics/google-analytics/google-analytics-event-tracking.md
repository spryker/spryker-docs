---
title: Google Analytics Event Tracking
description: Send the storefront ecommerce events, from viewing a product list to placing an order, to Google Analytics 4, and choose each event in the Back Office, globally or per store.
last_updated: Dec 10, 2026
template: concept-topic-template
related:
  - title: Install Google Analytics Event Tracking
    link: docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/install-google-analytics-event-tracking.html
  - title: Search Statistics
    link: docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html
  - title: Configuration Management feature
    link: docs/dg/dev/backend-development/configuration-management.html
---

Google Analytics Event Tracking sends what shoppers do in the storefront to Google Analytics 4 (GA4): which products they see in
lists and open, what they add to and remove from the cart, how far they get in the checkout, and what they buy. With these
events, GA4 shows the shopping funnel of your shop, for example in the **Purchase journey** and **Checkout journey** reports, and
which product lists, products, brands, and categories perform best.

Back Office users choose which events the shop sends, globally or per store, without changing code or redeploying. The storefront
sends the events through the Google tag (`gtag.js`), and only after the shopper's consent when consent is required.

{% info_block warningBox "Legal compliance" %}

Enabling an event allows the storefront to send the related shopper behavior data to GA4. Before enabling an event, verify that
your cookie consent mechanism and privacy policy cover the data being collected. Obtain shopper consent where required by
applicable law.

{% endinfo_block %}

## Related developer guides

- [Install Google Analytics Event Tracking](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/install-google-analytics-event-tracking.html)

## Configure Google Analytics in the Back Office

All settings are in the Back Office under **Configuration** > **Integrations**. Each setting applies to all stores or to one store:
in the scope selector, select **Default (All Stores)** to set the value for all stores, or a store, for example **DE**, to
override it for that store.

### Connect the storefront to GA4

In the **Google Analytics** tab, in **Storefront Tracking**, enter the **Measurement ID** of your GA4 web data stream, for example
`G-XXXXXXXXXX`. To find it, see [Find your Measurement ID](https://support.google.com/analytics/answer/9539598) in the Google
Analytics Help Center. The storefront loads the Google tag only while a Measurement ID is set.

**Data API Connection** connects the Back Office to GA4 for [Search Statistics](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html).
Event tracking does not need it.

![Google Analytics settings in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/google-analytics-settings.png)

### Choose the tracked events

In **Event Tracking**, the events are grouped by the part of the shopping journey they belong to: **Product Events**, **Cart
Events**, **Customer List Events**, and **Checkout Events**. Each group shows how many of its events are on, for example
**1 of 3 on**.

To turn events on or off:

1. In the scope selector, select **Default (All Stores)** or a store.
2. Expand a group and select or clear the checkbox of an event. To turn all events of a group on or off at once, use the checkbox in
   the group header.
3. Click **Save Configuration**.

![Event settings in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/google-analytics-event-settings.png)

The storefront reads the settings from storage. After you save a change, the Back Office shows a **Waiting for synchronisation**
badge next to the changed event and its group until the storefront has received the change. Until then, the storefront uses the
previous value.

All events are off by default, so a new installation or an upgrade sends nothing new until you turn the events on.

### Require shopper consent

In the **Tracking Consent** tab, **Require Consent** decides whether storefront tracking waits for the shopper's consent. While it
is on, Google Analytics starts only after the shopper accepted the analytics cookies in your shop's cookie banner: until then, the
storefront loads no Google tag, writes no Google Analytics cookie, and sends no event. Consent given on a page reports that page;
actions taken before the consent are not reported. When the shopper withdraws the consent, tracking stops at once.

Switch **Require Consent** off only in an environment without real shoppers, for example a test environment.

![Tracking Consent settings in the Back Office](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/miscellaneous/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking/tracking-consent-settings.png)

## What the storefront tracks

### Events

The following table lists the events you can turn on, and when the storefront sends each of them.

| GROUP | SETTING | GA4 EVENT | SENT WHEN |
| --- | --- | --- | --- |
| Product Events | View Item List | `view_item_list` | Product cards are shown in a product list. Each card is reported once per list and page, as soon as half of it is in view. |
| Product Events | Select Item | `select_item` | The shopper clicks a product card in a product list. |
| Product Events | View Item | `view_item` | The shopper opens a product details page. |
| Product Events | Search | `search_results`, `zero_search_results` | The shopper searches, and the search returns products or no products. |
| Cart Events | Add to Cart | `add_to_cart` | The shopper adds products to the cart, for example from the product details page, a product card, a shopping list, a wishlist, the quick order page, or by reordering a past order. |
| Cart Events | Remove from Cart | `remove_from_cart` | The shopper removes products from the cart or lowers their quantity on the cart page. |
| Cart Events | View Cart | `view_cart` | The shopper opens a cart page with at least one product. A reload is not counted. |
| Customer List Events | Add to Wishlist | `add_to_wishlist` | The shopper adds a product to a wishlist. |
| Checkout Events | Begin Checkout | `begin_checkout` | The shopper starts the checkout. |
| Checkout Events | Add Shipping Info | `add_shipping_info` | The shopper confirms the shipment step. The event includes the chosen shipment methods. |
| Checkout Events | Add Payment Info | `add_payment_info` | The shopper confirms the payment step. The event includes the chosen payment method, never payment details. |
| Checkout Events | Purchase | `purchase` | The order confirmation page is shown. The event includes the order reference, shipping, tax, and voucher codes, and is reported once per order, also after a reload. |

The cart, checkout, and purchase events include the value of the products in the shop's currency.

### Product data in the events

Every event reports a product with the same data, so GA4 can follow a product from the list to the purchase:

| GA4 FIELD | VALUE |
| --- | --- |
| Item ID | The SKU of the product, the same for all its variants. |
| Item name | The name of the product, the same for all its variants. |
| Item brand | The brand of the product. |
| Item variant | The attribute values the selected variant differs in, for example `Red / 64 GB`. |
| Item category, Item category 2 to 5 | The categories of the product, top level first. For example, a product in **Transport** > **Lift Carts** has the item category `Transport` and the item category 2 `Lift Carts`. |
| Price, Quantity | The unit price and the quantity of the action. |

To report by variant, the events also send the SKU of the variant as the custom item parameter `concrete_sku`. To use it in GA4
reports, register it as an item-scoped custom dimension, see [Create item-scoped custom dimensions](https://support.google.com/analytics/answer/14239695)
in the Google Analytics Help Center.

### Product lists

`view_item_list` and `select_item` name the list a product was shown in, so you can compare how well the lists of your shop
perform. The tracked lists are the catalog and search results, similar products, the up-selling products of the cart, product
alternatives and replacements, the products of a discount promotion, and the product lists of CMS pages and content items. Each
product carries its position in the list.

### Search events

[Search Statistics](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/search-statistics.html)
reports on the search events. While **Search** is off, Search Statistics receives no new data for the affected stores. Both
search events include the following parameters:

| PARAMETER | DESCRIPTION |
| --- | --- |
| `search_term` | The query the shopper entered. |
| `results_count` | The number of products the search returned. |
| `store` | The store in which the shopper searched, for example `DE`. |
| `locale` | The locale in which the shopper searched, for example `en_US`. |

### Personal data in page addresses

With every event, the Google tag sends the address of the page. The storefront removes the parts that can contain personal data:
query parameters other than the campaign parameters, such as `utm_source` or `gclid`, and personal names in the address, such as
the name of a wishlist. As a result, GA4 site search reports, which read the search term from the page address, stay empty; use the
search events instead.

## Limitations

- **Data delay**: GA4 processes incoming events with a delay of up to 48 hours. To check events in real time, use
  [DebugView](https://support.google.com/analytics/answer/7201382).
- **No retroactive data**: Turning on an event does not recover the events that occurred while it was off.
- **Ad blockers and browser tracking protection**: Shoppers whose browser blocks the Google tag send no events, so GA4
  underreports their visits.
- **Add to cart counts the intention**: Outside the cart page, `add_to_cart` is sent when the shopper clicks, before the shop
  confirms the addition. An addition the shop rejects, for example because of missing stock, is still counted, so the number of
  additions can be slightly higher than the number of products that reached carts.
- **Cart page without the cart async mode**: When the shop reloads the cart page after every change, changes on the cart page are
  reported when the shopper submits them, also when the cart rejects them, for example a quantity above the available stock. A
  product added with the quick add form of the cart page is reported by its SKU only, without name, brand, or category.
- **Actions that are not tracked**: The following actions change the cart without sending an event:
    - Adding the products of one or more shopping lists to the cart from the shopping lists overview page. Adding them from a
      shopping list page is tracked.
    - Reordering from the order history list. Reordering from the order details page is tracked.
    - Converting a quote request to a cart by an agent in the Agent Assist mode.
    - Clearing or deleting a cart, for example from the list of the shopper's carts. Removing products on the cart page is tracked
      as `remove_from_cart`.
