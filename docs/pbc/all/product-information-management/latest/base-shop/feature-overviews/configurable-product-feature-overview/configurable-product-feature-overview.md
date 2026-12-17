---
title: Configurable Product feature overview
description: Learn about selling complex products with modular designs or services using the Spryker Configurable product feature.
last_updated: Dec 17, 2026
template: concept-topic-template
related:
  - title: Integrating an external CPQ with Spryker
    link: docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html
redirect_from:
  - /docs/scos/user/features/202108.0/configurable-product-feature-overview.html
  - /docs/scos/user/features/201903.0/configurable-product-feature-overview.html
  - /docs/scos/user/features/201907.0/configurable-product-feature-overview.html
  - /docs/scos/user/features/202311.0/configurable-product-feature-overview.html
  - /docs/scos/dev/feature-walkthroughs/202108.0/configurable-product-feature-walkthrough/configurable-product-feature-walkthrough.html
  - /docs/scos/dev/feature-walkthroughs/202204.0/configurable-product-feature-walkthrough/configurable-product-feature-walkthrough.html  
  - /docs/scos/dev/feature-walkthroughs/202311.0/configurable-product-feature-walkthrough/configurable-product-feature-walkthrough.html  
  - /docs/pbc/all/product-information-management/202311.0/configurable-product-feature-overview/configurable-product-feature-overview.html
  - /docs/pbc/all/product-information-management/202204.0/base-shop/configurable-product-feature-overview/configurable-product-feature-overview.html
  - /docs/pbc/all/product-information-management/202311.0/base-shop/configurable-product-feature-overview/configurable-product-feature-overview.html
  - /docs/pbc/all/product-information-management/202204.0/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html
  - /docs/scos/user/features/202200.0/configurable-product-feature-overview.html
---

The *Configurable Product* feature introduces a new type of product, a configurable product, that customers can customize.

The feature lets you sell complex products with modular designs or services. For example, if you sell clothes, your customers can define the material and color and add their names to the product. Or if you are selling a service, you can allow them to select a preferred date and time for the service delivery.

## Configurable product

A *configurable product* is a product that customers can customize based on the parameters provided in a [product configurator](#product-configurator).

For example, if you are selling an industrial water treatment system, before purchasing it, customers can configure parameters such as the flow rate, filtration type, and tank material.

### Configuring a configurable product

To configure a product, a customer opens a product configurator from the *Product Details* page by clicking the **Configure** button. They are then redirected back to the *Product Details* page and can add the configured product to the wishlist or cart.

![configure-button-on-product-details-page](https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/configure-button-on-product-details-page.png)

After adding a configurable product to the cart, a customer can change the product configuration from the **Cart** page.

![configure-button-on-the-cart-page](https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/configure-button-on-the-cart-page.png)

### Creating configurable products

Configurable products are created in two steps:

1. A Back Office user creates regular products, or a developer imports them. See [Creating an abstract product](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/manage-in-the-back-office/products/manage-abstract-products-and-product-bundles/create-abstract-products-and-product-bundles.html) to learn how they create products in the Back Office or [File details: product_concrete.csv](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/import-and-export-data/products-data-import/import-file-details-product-concrete.csv.html) to learn about the file they import.
2. A Back Office user converts a regular product into a configurable product by uploading a [configuration file](#configuration-files) in the **Configurator Setup** tab of the product variant, or a developer imports configuration parameters. See [Edit product variants](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/manage-in-the-back-office/products/manage-product-variants/edit-product-variants.html#configurator-setup-tab) to learn how they upload a configuration file or [File details: product_concrete_pre_configuration.csv](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/import-and-export-data/import-file-details-product-concrete-pre-configuration.csv.html) to learn about the file they import.

### Configuration files

A *configuration file* contains the configuration of a configurable product in the format of its product configurator. Each product configurator defines its own format.

In the **Configurator Setup** tab of a product variant, a Back Office user gets a configuration file, changes the configuration in it, and uploads it. To get a file, they download the current configuration of the product or the template of a product configurator. A *template* is a starter configuration that a product configurator provides.

The product configurator that an uploaded file belongs to is determined from the content of the file. Before the configuration is saved, this product configurator validates it:

- If the configuration is valid, it becomes the configuration of the product, and the tab shows its summary.
- If the configuration has errors, neither the configuration nor the other changes of the product are saved. The tab lists each error with its location in the file, so the Back Office user knows what to fix.

The product configuration import validates the imported configurations in the same way. An invalid row is not imported, and the import reports the SKU of the product with each error. The configurations of a product configurator that provides no validation are imported without it.

The product configurators that Back Office users can set up products for depend on your project. For the plugins a product configurator provides for this, see [Install the Product Configuration feature](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/install-features/install-the-product-configuration-feature.html).

#### Configured products after a configuration change

A saved configuration applies to the products that customers configure after it's saved. Products that customers have already configured keep their configuration, including its options and prices:

- In carts, wishlists, and shopping lists.
- On the *Product details* page, until the customer's session ends, for example, when they log out.

With the example product configurator, a customer who opens the configurator for such a product again sees the earlier configuration. To configure the product with the new configuration, the customer removes it from the cart, wishlist, or shopping list and configures it again on the *Product details* page. If they configured the product on the *Product details* page before, they can do this only in a new session.

To find the products configured with an earlier configuration, a developer can compare the `basisHash` property of the configuration that the example product configurator saves with the SHA-256 hash of the current configuration of the product.

### Managing configurable products

A Back Office user can add configurable products as regular products to pages, categories, and content items.

They can see which products are configurable in the product catalog and edit them as regular products. To change the configuration of a product, they upload a new configuration file in the **Configurator Setup** tab of the product variant. See [Configuration files](#configuration-files).

![configurable-product-entry-in-the-back-office](https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/configurable-product-entry-in-the-back-office.png)

In the orders, a Back Office user can see which products are configurable. They can also see the configuration of each product, but they cannot change the selected parameters.

![order-with-a-configurable-product](https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/order-with-a-configurable-product.png)

## Product configurator

A *product configurator* is a tool that lets customers customize the product parameters provided by the shop owner or product manufacturer.

You can create a product configurator as a part of your shop or integrate a third-party one. To connect an external configure, price, quote (CPQ) system, see [Integrating an external CPQ with Spryker](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration.html). The feature is shipped with an [example product configurator](#example-product-configurator). The example product configurator allows configuring the parameters of an industrial water treatment system, such as *Flow Rate*, *Filtration Type*, *Tank Material*, *Control System*, *Inlet Connection*, and *Power Supply*.

![examplary-product-configurator](https://spryker.s3.eu-central-1.amazonaws.com/docs/Features/Product+Management/Configurable+Product/Configurable+Product+feature+overview/examplary-product-configurator.png)

### Example product configurator

The example product configurator shows how a product configurator works with a Spryker shop. Use it to try the feature and as a reference when you build or integrate your own product configurator. The example product configurator is part of the `spryker-shop/date-time-configurator-page-example` module. To install it, see [Install an example date-time product configurator](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/install-features/install-the-product-configuration-feature.html#install-an-example-date-time-product-configurator).

The example product configurator has no product data of its own. It shows the [configuration file](#configuration-files) saved for the product: when a customer clicks **Configure**, the shop passes this configuration to the configurator, which renders its option groups, options, rules, and prices. So the configuration that a Back Office user uploads in the **Configurator Setup** tab is what customers select from. For how a new configuration affects products that customers already configured, see [Configured products after a configuration change](#configured-products-after-a-configuration-change).

The static `configurator.json` file next to the configurator entry point is used only for configurations in other formats, not for configurations uploaded in the Back Office. For details, see [Frontend application](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html#frontend-application).

#### Limitations of the example product configurator

The product configurations, the **Configurator Setup** tab, and the integration of configurable products with the shop are ready for production. The limitations below apply only to the example configurator application, where customers select the options.

{% info_block warningBox "Do not use the example configurator application in production" %}

Before you use the example configurator application, or an application based on its code, in production, fix the following issues:

- **The configurator signs any data that it receives.** The shop accepts a configurator response only if its checksum is valid. The example configurator calculates this checksum on its server for any data that the browser sends to it. A customer can send their own price or mark their configuration as complete and get a valid checksum for it.
- **Prices and rules are evaluated only in the browser.** The shop uses the price that the configurator returns. By default, the shop checks only the mandatory fields, the checksum, and the timestamp of a configurator response. It does not recalculate the price or check the selected options against the configuration saved for the product.
- **The configurator does not authenticate customers.** It trusts the customer, store, currency, and price mode parameters that it receives. The token in the configurator URL is the ID of the configurator session, so anyone who has the URL can read the request data of this session.
- **The configurator is an example module.** The `spryker-shop/date-time-configurator-page-example` module has a `0.x` version, so its updates can break backward compatibility.

To use a product configurator in production, calculate the price on the server from the configuration saved for the product, sign the response only after this calculation, and validate the returned selection and price in the shop before saving them.

{% endinfo_block %}

Functionally, the example product configurator lets customers select exactly one option per option group, and its rules can only exclude or require options of other groups.

### How a Spryker shop interacts with a product configurator

A Spryker shop interacts with product configurators using parameters. When a customer is redirected from a Spryker shop to the configurator page, the shop passes the customer and product parameters. When the customer is redirected back to the shop, the configurator passes the updated parameters back.

The behavior of the configurator is based on the parameters passed by a shop. For example, a shop passes the `localeName` parameter. If a customer is redirected from a page in German, the configurator is shown in German. Also, the shop passes the URL of the page the customer is redirected from. After the customer saves the configuration, the configurator uses this URL to redirect them back to the same page.

The selected configuration is also passed back to the shop as parameters. The shop uses the parameters to display the selected configuration on all related pages and process the order with the product.

### Parameter types

There are two parameter types: configuration parameters and display parameters.

*Configuration parameters* are used by shops to interact with product configurators.

*Display parameters* are used to display product configuration on the Storefront and in the Back Office.

Display parameter values are usually converted from configuration parameter values to show data in a user-friendly format. For example, a product configurator passes the configuration parameter to a shop: `"filtration": "reverse_osmosis"`. Since, in the configurator, `reverse_osmosis` stands for the human-readable option `Reverse Osmosis`, the shop displays **Filtration Type: Reverse Osmosis**.

![display-data-in-a-configurator](https://spryker.s3.eu-central-1.amazonaws.com/docs/Features/Product+Management/Configurable+Product/Configurable+Product+feature+overview/display-data-in-a-configurator.png)


### Availability calculation in a product configurator

The availability of a configurable product is based on the selected configuration.

A customer selects the quantity of a product in a configurator or a shop. If a configurator allows them to select a product quantity, it passes the specified quantity to the shop as a parameter. Otherwise, it passes the availability as a parameter, and they select the product quantity in the shop.

If a configurator does not pass availability, [regular product availability](/docs/pbc/all/warehouse-management-system/{{page.version}}/marketplace/install-features/install-the-marketplace-inventory-management-feature.html) is used.

### Price calculation in a product configurator

The price of a configurable product is based on the selected configuration. When a customer chooses a configuration, the product's price in the selected configuration is displayed. After they save the configuration, the product price in the selected configuration is passed to the shop. The customer is redirected back to the shop where they can purchase the product for the price.

If the configurator does not provide a price, [a regular product price](/docs/pbc/all/price-management/{{site.version}}/base-shop/prices-feature-overview/prices-feature-overview.html) is used.

### Complete and incomplete configuration

When [importing configurable products](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/import-and-export-data/import-file-details-product-concrete-pre-configuration.csv.html), a developer defines if the configuration is complete for each product. A configuration that a Back Office user uploads in the **Configurator Setup** tab is always incomplete, so customers open the configurator before they purchase the product.

If the configuration is complete, on the *Product details* page, a customer sees a message that the configuration is complete. By default, the message is followed by the first three descriptive attributes set in the configurator. Under the attributes, the **Show** and **Hide** buttons let the customer expand and collapse the remaining attributes to review them. The customer can purchase the product without again opening the configurator and selecting parameters, if they determine the configuration is complete.

![configurtion-complete-message](https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/configurtion-complete-message.png)

If the configuration is not complete, on the *Product details* page, a customer sees a message that the configuration needs to be completed. To purchase the product, they open the configurator and select a configuration. However, they can add a product with an incomplete configuration to a wishlist. In this scenario, they can finish the configuration from the *Wishlist* page.

![incomplete-configurtion-message](https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/incomplete-configurtion-message.png)


Even if all the parameter values are [preconfigured](#preconfigured-parameter-values), but the configuration is not complete, a customer has to open the configurator and save the configuration. They are not required to change the preconfigured values, though.

![configuration-is-not-complete-message-with-preconfigured-parameters](https://spryker.s3.eu-central-1.amazonaws.com/docs/Features/Product+Management/Configurable+Product/Configurable+Product+feature+overview/configuration-is-not-complete-message-with-pre-configured-parameters.png)

#### Request for Quote with a configurable product

The information in the [Complete and incomplete configuration](#complete-and-incomplete-configuration) section applies to [Quotation Process & RFQ](/docs/pbc/all/request-for-quote/{{page.version}}/request-for-quote.html) functionalities. A customer can only request a quote for a product with a complete configuration.

#### Shopping List with a configurable product

The information in the [Complete and incomplete configuration](#complete-and-incomplete-configuration) section applies to the [Shopping List](/docs/pbc/all/shopping-list-and-wishlist/{{site.version}}/base-shop/shopping-lists-feature-overview/shopping-lists-feature-overview.html) functionality. A customer can add products with the complete or incomplete configuration.

#### Wish List with a configurable product

The information in the [Complete and incomplete configuration](#complete-and-incomplete-configuration) section applies to the [Wish List](/docs/pbc/all/shopping-list-and-wishlist/{{site.version}}/base-shop/wishlist-feature-overview.html) functionality. A customer can add products with the complete or incomplete configuration.

### Preconfigured parameter values

When a developer creates configurable products by importing them, or a Back Office user uploads a configuration file, they can preconfigure parameter values. If customers choose to configure such a product, they start with the preconfigured parameter values and can change them.

If a developer also defines that the configuration of such a product is complete, a customer sees the preconfigured parameter values on the *Product details* page. They can add the product to the cart without adjusting the configuration.

If a developer defines that the configuration of such a product needs to be completed, on the *Product details* page a customer does not see the preconfigured parameter values. However, they are still assigned to the product. The customer has to configure the product, but they can keep the same preconfigured parameter values.

## Configurable product on the Storefront

Customers configure a product on the Storefront as follows:

<iframe width="960" height="720" src="https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/configurable-product-on-the-storefront.mp4" frameborder="0" allowfullscreen></iframe>

<a href="https://spryker.s3.eu-central-1.amazonaws.com/docs/scos/user/features/configurable-product-feature-overview/configurable-product-on-the-storefront.mp4" target="_blank" rel="noopener">Watch the video: configurable product on the Storefront</a>

## Related Business User documents

|BACK OFFICE USER GUIDES|
|---|
| [Edit product variants](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/manage-in-the-back-office/products/manage-product-variants/edit-product-variants.html) |

## Related Developer documents

|INSTALLATION GUIDES | MIGRATION GUIDES | DATA IMPORT | REFERENCES |
|---------|---------|---------|---------|
| [Install the Product Configuration feature](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/install-features/install-the-product-configuration-feature.html) | | | |
| [Install the Product feature](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/install-features/install-the-product-feature.html)| [Upgrade the ProductConfiguration module](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-productconfiguration-module.html) | [File details product_concrete_pre_configuration.csv](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/import-and-export-data/import-file-details-product-concrete-pre-configuration.csv.html)  | [Configuration process flow of Configurable Product](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/feature-overviews/configurable-product-feature-overview/configuration-process-flow-of-configurable-product.html) |
| [Install the Product Configuration Glue API](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/install-glue-api/install-the-product-configuration-glue-api.html) |[Upgrade the ProductConfigurationStorage module](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-productconfigurationstorage-module.html)   |  | [Create a product configurator](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html) |
|   | [Upgrade the ProductConfigurationsPriceProductVolumesRestApi module](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-productconfigurationspriceproductvolumesrestapi-module.html)  |  |  |
|   | [Upgrade the ProductConfigurationsRestApi module](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-productconfigurationsrestapi-module.html)  |  |  |
|   | [Upgrade the ProductConfigurationWidget module](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-productconfigurationwidget-module.html)  |  |  |
|   | [Upgrade the ProductConfiguratorGatewayPage module](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-productconfiguratorgatewaypage-module.html)  |  |  |
