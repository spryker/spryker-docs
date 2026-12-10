---
title: "Tutorial: Integrate any search engine into a project"
description: Learn how to integrate any external search engine instead of the default Elasticsearch.
last_updated: Dec 10, 2026
template: howto-guide-template
originalLink: https://documentation.spryker.com/2021080/docs/tutorial-integrating-any-search-engine
originalArticleId: 1e7707ed-2b13-41d8-bdb8-c6013ac4587b
redirect_from:
  - /2021080/docs/tutorial-integrating-any-search-engine
  - /2021080/docs/en/tutorial-integrating-any-search-engine
  - /docs/tutorial-integrating-any-search-engine
  - /docs/en/tutorial-integrating-any-search-engine
  - /v6/docs/tutorial-integrating-any-search-engine
  - /v6/docs/en/tutorial-integrating-any-search-engine
  - /docs/scos/dev/tutorials-and-howtos/introduction-tutorials/tutorial-integrating-any-search-engine-into-a-project.html
  - /docs/pbc/all/search/202311.0/tutorials-and-howtos/tutorial-integrate-any-search-engine-into-a-project.html
---

In a Spryker-based project, you can use any external search provider instead of the default Elasticsearch. This tutorial shows how to replace the default Elasticsearch with any other search engine.

## Challenge description

Every search engine comes along with its own functionalities and search approaches. However, in most search platforms, the integration of search and search suggestions is similar.

This tutorial shows how to integrate the FACT-Finder (PHP) search platform. A system integrator development team can use this guide to integrate other platforms, taking into account the differences between the target search platform.

The integration is following the concept described in [Search Migration Concept](/docs/pbc/all/search/latest/base-shop/install-and-upgrade/search-migration-concept.html).

## Challenge solving highlights

To use FACT-Finder as a search data provider, do the following:

1. [Execute search and search suggestion requests](#executing), which implies the following actions:

    1. Handling the search request.
    2. Building a query object from the customer's request. Usually, the request contains a query string, facets, and pagination. All project-specific parameters must be used.
    3. Making a request to FACT-Finder with the built query object.
    4. Mapping the response to the shop's specific format.

2. [Handle search update events](#populate).

<a name="executing"></a>

### Executing search and search suggestion requests

To execute the search and search suggestion requests, follow these steps. The examples place the FACT-Finder classes in a project module named `FactFinderSearch`.

#### 1. Build and pass a query

1. Define, for example, the `FfSearchQueryTransfer` object, which must contain at least `searchString` (string, customer's input) and `requestParams` (array, containing, for example, pagination and filters):

**src/Pyz/Shared/FactFinderSearch/Transfer/fact_finder_search.transfer.xml**

```xml
<transfer name="FfSearchQuery">
    <property name="searchString" type="string"/>
    <property name="requestParams" type="array" singular="requestParam"/>
</transfer>
```

2. Create a query model—for example, `FactFinderQuery`. The basic version can look like this:

<details>
<summary>src/Pyz/Client/FactFinderSearch/Query/FactFinderQuery.php</summary>

```php
<?php

namespace Pyz\Client\FactFinderSearch\Query;

use Generated\Shared\Transfer\FfSearchQueryTransfer;
use Generated\Shared\Transfer\SearchContextTransfer;
use Pyz\Client\FactFinderSearch\Plugin\FFSearchAdapterPlugin;
use Spryker\Client\SearchExtension\Dependency\Plugin\QueryInterface;
use Spryker\Client\SearchExtension\Dependency\Plugin\SearchContextAwareQueryInterface;

class FactFinderQuery implements QueryInterface, SearchContextAwareQueryInterface
{
    /**
     * @var FfSearchQueryTransfer
     */
    private $searchQueryTransfer;

    /**
     * @var SearchContextTransfer
     */
    private $searchContextTransfer;

    /**
     * @param FfSearchQueryTransfer $queryTransfer
     */
    public function __construct(FfSearchQueryTransfer $queryTransfer)
    {
        $this->searchQueryTransfer = $queryTransfer;
    }

    /**
     * @inheritDoc
     */
    public function getSearchQuery()
    {
        return $this->searchQueryTransfer;
    }

    /**
     * @inheritDoc
     */
    public function getSearchContext(): SearchContextTransfer
    {
        $this->searchContextTransfer = $this->searchContextTransfer ?? (new SearchContextTransfer())->setSourceIdentifier(FFSearchAdapterPlugin::FACT_FINDER);

        return $this->searchContextTransfer;
    }

    /**
     * @inheritDoc
     */
    public function setSearchContext(SearchContextTransfer $searchContextTransfer): void
    {
        $this->searchContextTransfer = $searchContextTransfer;
    }
}
```

</details>

3. To send search and search suggestion requests to FACT-Finder, override the `catalogSearch()` and `catalogSuggestSearch()` methods of `Spryker\Client\Catalog\CatalogClient` on the project level. The following example overrides `catalogSuggestSearch()`. Override `catalogSearch()` in the same way:

**src/Pyz/Client/Catalog/CatalogClient.php**

```php
<?php

namespace Pyz\Client\Catalog;

use Generated\Shared\Transfer\FfSearchQueryTransfer;
use Pyz\Client\FactFinderSearch\Query\FactFinderQuery;
use Spryker\Client\Catalog\CatalogClient as SprykerCatalogClient;

class CatalogClient extends SprykerCatalogClient
{
    public function catalogSuggestSearch($searchString, array $requestParameters = [])
    {
        $searchQuery = $this->buildFFSearchQuery($searchString, $requestParameters);

        return $this
            ->getFactory()
            ->getSearchClient()
            ->search($searchQuery);
    }

    private function buildFFSearchQuery($searchString, array $requestParameters): FactFinderQuery
    {
        $ffSearchQueryTransfer = new FfSearchQueryTransfer();
        $ffSearchQueryTransfer->setSearchString($searchString)
            ->setRequestParams($requestParameters);

        return new FactFinderQuery($ffSearchQueryTransfer);
    }
}
```

#### 2. Execute the search request

To handle search requests through a different source, you need your own model implementing the `SearchAdapterPluginInterface` interface.

The following is a template for this model:

<details>
<summary>src/Pyz/Client/FactFinderSearch/Plugin/FFSearchAdapterPlugin.php</summary>

```php
<?php

namespace Pyz\Client\FactFinderSearch\Plugin;

use Generated\Shared\Transfer\SearchContextTransfer;
use Generated\Shared\Transfer\SearchDocumentTransfer;
use Spryker\Client\SearchExtension\Dependency\Plugin\QueryInterface;
use Spryker\Client\SearchExtension\Dependency\Plugin\SearchAdapterPluginInterface;

class FFSearchAdapterPlugin implements SearchAdapterPluginInterface
{
    const FACT_FINDER = 'FACT_FINDER';

    /**
     * @inheritDoc
     */
    public function search(QueryInterface $searchQuery, array $resultFormatters = [], array $requestParameters = [])
    {
        // TODO: Request FACT-Finder and return the mapped response, see the following steps.
        return [];
    }

    /**
     * @inheritDoc
     */
    public function readDocument(SearchDocumentTransfer $searchDocumentTransfer): SearchDocumentTransfer
    {
        // TODO: Implement readDocument() method.
    }

    /**
     * @inheritDoc
     */
    public function deleteDocument(SearchDocumentTransfer $searchDocumentTransfer): bool
    {
        // TODO: Implement deleteDocument() method.
    }

    /**
     * @inheritDoc
     */
    public function deleteDocuments(array $searchDocumentTransfers): bool
    {
        // TODO: Implement deleteDocuments() method.
    }

    /**
     * @inheritDoc
     */
    public function isApplicable(SearchContextTransfer $searchContextTransfer): bool
    {
        return $searchContextTransfer->getSourceIdentifier() === self::FACT_FINDER;
    }

    /**
     * @inheritDoc
     */
    public function writeDocument(SearchDocumentTransfer $searchDocumentTransfer): bool
    {
        // TODO: Implement writeDocument() method.
    }

    /**
     * @inheritDoc
     */
    public function writeDocuments(array $searchDocumentTransfers): bool
    {
        // TODO: Implement writeDocuments() method.
    }

    /**
     * @inheritDoc
     */
    public function getName(): string
    {
        return self::FACT_FINDER;
    }
}
```

</details>

The `isApplicable()` method in the preceding template returns `true` only for the `FACT_FINDER` source identifier, so the Search client sends only FACT-Finder requests to this adapter.

To make the Search client use the adapter, add it to the adapter plugins. The Search client sends each request to the first adapter whose `isApplicable()` method returns `true`. Keep the adapters that your project already registers, such as `ElasticsearchSearchAdapterPlugin`, because they handle the other search data, such as CMS pages and categories:

**src/Pyz/Client/Search/SearchDependencyProvider.php**

```php
<?php

namespace Pyz\Client\Search;

use Pyz\Client\FactFinderSearch\Plugin\FFSearchAdapterPlugin;
use Spryker\Client\Search\SearchDependencyProvider as SprykerSearchDependencyProvider;
use Spryker\Client\SearchElasticsearch\Plugin\ElasticsearchSearchAdapterPlugin;

class SearchDependencyProvider extends SprykerSearchDependencyProvider
{
    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\SearchAdapterPluginInterface>
     */
    protected function getClientAdapterPlugins(): array
    {
        return [
            new FFSearchAdapterPlugin(),
            new ElasticsearchSearchAdapterPlugin(),
        ];
    }
}
```

Search update events of product data reach the adapter through the same source identifier. To configure them, see [Populate FACT-Finder with product data](#populate).

#### 3. Request data from FACT-Finder

Implement method search in the adapter plugin.
Your search function receives `FactFinderQuery` with `FfSearchQueryTransfer` in it as the first argument.

Prepare proper request to a FACT-Finder based on these parameters.

The `$resultFormatters` and `$requestParameters` arguments of `search()` are empty unless your `CatalogClient` passes them to `SearchClient::search()`.

#### 4. Map response

The general idea behind the mapping of the response is to make sure you can display the received data.

The FACT-Finder module provides a response in `FactFinderSdkSearchResponse`, but Spryker provides the complete rendering of the search results and search suggestions based on the response from the default search provider, which is Elasticsearch.

To use the FACT-Finder response, map it to the structure that the Elasticsearch result formatter plugins produce: an associative array whose keys are the formatter names, such as `facets`, `sort`, `pagination`, `products`, and `spellingSuggestion`.
Return an array, not a JSON object or a transfer object, because the Storefront `CatalogController` and the Glue API catalog search accept only an array.

<details><summary>Code sample of a response from the search provider:</summary>

```json
{
  "facets": {
    "category": {},
    "price-DEFAULT-EUR-GROSS_MODE": {},
    "rating": {},
    "label": {},
    "color": {},
    "storage_capacity": {},
    "brand": {},
    "touchscreen": {},
    "weight": {},
    "merchant_name": {}
  },
  "sort": {
    "sortParamNames": [],
    "sortParamLocalizedNames": [],
    "currentSortParam": "",
    "currentSortOrder": ""
  },
  "pagination": {},
  "products": [
    {
      "images": [
        {
          "fk_product_image_set": 277,
          "id_product_image": 277,
          "product_image_key": "product_image_302",
          "updated_at": "2020-08-20 10:03:03.710824",
          "external_url_small": "https:\/\/d2s0ynfc62ej12.cloudfront.net\/b2c\/23294027-3072.jpg",
          "external_url_large": "https:\/\/d2s0ynfc62ej12.cloudfront.net\/b2c\/23294027-3072.jpg",
          "created_at": "2020-08-20 10:03:03.710824",
          "id_product_image_set_to_product_image": 277,
          "sort_order": 0,
          "fk_product_image": 277
        }
      ],
      "id_product_labels": [],
      "price": 32166,
      "abstract_name": "Samsung Galaxy S5 mini",
      "id_product_abstract": 65,
      "type": "product_abstract",
      "prices": {
        "DEFAULT": 32166
      },
      "abstract_sku": "065",
      "url": "\/en\/samsung-galaxy-s5-mini-65"
    }
  ],
  "spellingSuggestion": null
}
```

</details>

The sample shows the structure only. For the values, use the objects that the Elasticsearch result formatters return. For example, the Storefront catalog page shows only facets that are `FacetSearchResultTransfer` or `RangeSearchResultTransfer` objects, and, when the customer cannot see prices, it calls `getSortParamNames()` on the `sort` value, a `SortSearchResultTransfer` object.

{% info_block infoBox %}

To see what is supported by Spryker's template, refer to `CatalogDependencyProvider::createCatalogSearchResultFormatterPlugins`.

{% endinfo_block %}

For the structure of search suggestions, check `CatalogDependencyProvider::createSuggestionResultFormatterPlugins` in the same way.

<a name="populate"></a>

### Populate FACT-Finder with product data

To handle search update events, use the instructions from the following sections.


#### 1. Adjust the Adapter plugin

To handle search update events, you have to implement the following methods of the `SearchAdapterPluginInterface`:

- `deleteDocument()` — removes one document. The `id` property of the received `SearchDocumentTransfer` holds the document key.
- `deleteDocuments()` — removes documents in bulk. It receives a list of `SearchDocumentTransfer` objects.
- `writeDocument()` — stores one document. The `data` property of the received `SearchDocumentTransfer` holds the document.
- `writeDocuments()` — stores documents in bulk. It receives a list of `SearchDocumentTransfer` objects.

#### 2. Handle the events

Since Spryker stores not only product data in Elasticsearch, but also CMS pages and categories, you have to make sure that only product data is handled by the FACT-Finder adapter.

To achieve this, in `src/Pyz/Zed/ProductPageSearch/Persistence/Propel/Schema/spy_product_page_search.schema.xml`, set the `type` of the `params` parameter of the synchronization behavior to the source identifier of the adapter class. The Synchronization module sends this type as the source identifier of each search document, and the Search client passes the document to the adapter whose `isApplicable()` method returns `true` for it.

```xml
<?xml version="1.0"?>
<database xmlns="spryker:schema-01" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" name="zed" xsi:schemaLocation="spryker:schema-01 https://static.spryker.com/schema-01.xsd"
          namespace="Orm\Zed\ProductPageSearch\Persistence"
          package="src.Orm.Zed.ProductPageSearch.Persistence">

    <table name="spy_product_abstract_page_search">
        <behavior name="synchronization">
            <parameter name="params" value='{"type":"FACT_FINDER"}'/>
        </behavior>
    </table>

    <table name="spy_product_concrete_page_search">
        <behavior name="synchronization">
            <parameter name="params" value='{"type":"FACT_FINDER"}'/>
        </behavior>
    </table>

</database>
```

The synchronization behavior writes the `params` value into the generated Propel entity classes. To apply the change, run `console propel:install`.

The `console sync:data` command does not use this schema parameter. It takes the type from the `getParams()` method of `ProductPageSynchronizationDataPlugin` and `ProductConcretePageSynchronizationDataBulkPlugin`, which return `page`. To resynchronize product data to FACT-Finder with this command, override `getParams()` of these plugins on the project level.

#### 3. Map data

To load and map data properly, you might have to adjust data loaders, expanders, and mappers in `ProductPageSearchDependencyProvider`, both for product abstract and product concrete.

After completing these steps, the search engine is integrated into your project.

## Using search service provider in Glue API

The Glue API catalog search converts the `sort` value of the response to an array with `toArray()` when it is a transfer object, and reads the `sortParamNames`, `currentSortParam`, and `currentSortOrder` fields from it.

Glue API adds `sortParamLocalizedNames` itself, from the `catalog.sort.*` glossary keys, so your response does not need this field. As a reference, use the `RestCatalogSearchSortTransfer` transfer object.
