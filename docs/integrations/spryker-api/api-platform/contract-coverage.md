---
title: Prove API Platform contract coverage
description: Declare which API Platform operations, validation rules, and response attributes your tests cover, and let a CI gate fail the build on any gap.
last_updated: Dec 23, 2026
template: howto-guide-template
related:
  - title: Test API Platform resources
    link: docs/integrations/spryker-api/api-platform/testing.html
  - title: Resource schemas
    link: docs/integrations/spryker-api/api-platform/resource-schemas.html
  - title: Validation schemas
    link: docs/integrations/spryker-api/api-platform/validation-schemas.html
  - title: API Platform
    link: docs/integrations/spryker-api/api-platform/api-platform.html
---

Contract coverage turns "the tests pass" into "every operation, validation rule, and required response attribute this resource declares has a test that asserts on it". You declare what a test covers with three attributes, and a CI gate diffs those declarations against the generated resource classes:

- `CoversApiOperation`: the operation the test asserts on.
- `CoversApiValidation`: the validation rule the test exercises.
- `CoversApiRequiredResponseAttributes`: marks the test that asserts every required attribute of the operation's success response.

All three live in the `Spryker\ApiPlatform\Contract\Attribute` namespace.

The gate also measures further dimensions: error codes, request attributes, includes, ownership scenarios, example replay, thrown statuses, and typed attributes. A dimension is only reported until you enforce it. See [Enforce more dimensions](#enforce-more-dimensions).

This gives you two things a green test run alone does not:

- A reviewer reading a test method sees the verb, the URL, the validation rule it exercises, and whether it round-trips the response body, without reading the body.
- The build fails when a resource gains an operation, a validation rule, or a required response attribute that no test covers.

## Annotate a test

Declare the one operation the test asserts on. Do not declare the requests the arrange step makes. Import the attributes and write them as short names:

```php
#[CoversApiOperation('POST', '/wishlists')]
#[CoversApiValidation('wishlists', 'name', 'NotBlank')]
public function testGivenABlankNameWhenPostWishlistThenItRespondsUnprocessableEntity(): void
```

`CoversApiOperation(verb, uriTemplate)` takes the OpenAPI `uriTemplate`, such as `/wishlists/{wishlistUuid}/wishlist-items`. Without a `status`, it covers the operation's success response. With one, it declares the error response the test asserts on:

```php
#[CoversApiOperation('GET', '/wishlists/{uuid}', status: Response::HTTP_NOT_FOUND)]
```

`CoversApiValidation(resource, attribute, rule)` takes the resource short name, the guarded attribute, and the rule identifier. Add it only to tests that assert a `4xx` validation outcome. The rule identifier is the Symfony constraint's own short name, such as `'NotBlank'`, `'Email'`, or `'Type'`, so a constraint nobody has annotated before needs no registration. The few constraints that do not follow that default are cases of the `Rule` enum, such as `Rule::LENGTH_MIN` and `Rule::LENGTH_MAX` for the two bounds of `Length`.

`CoversApiValidation` binds to the `CoversApiOperation` on the same method, which names the operation the rule was exercised against. A method that carries `CoversApiValidation` without a `CoversApiOperation` fails the coverage collection.

`CoversApiOperation` and `CoversApiValidation` are repeatable, but keep one asserted operation per test method.

`CoversApiOperation` has more optional arguments: `code` declares the error code that the test asserts on, and `scenario` declares a named scenario, such as `Scenario::FOREIGN_OWNER`. See [Declared error codes](#declared-error-codes) and [Ownership scenarios](#ownership-scenarios).

## Cover the response attributes

Every readable property of a resource is part of its success response contract. So every success operation needs exactly one test that asserts each required response attribute against the fixture that test created. Mark that test with `CoversApiRequiredResponseAttributes` next to a success `CoversApiOperation`:

```php
#[CoversApiOperation('GET', '/agent-customer-search')]
#[CoversApiRequiredResponseAttributes]
public function testGivenACustomerWithAllDeclaredRequiredAttributesWhenTheCollectionIsRequestedByEmailThenAllRequiredResponseAttributesAreReturned(): void
```

The attribute takes no arguments on purpose. The set of required attributes is read from the generated `#[ApiResource]` class at runtime, so a list in the test could only drift from the schema. Without a success `CoversApiOperation` on the same method, the coverage collection fails.

Assert through the helpers of the base test case, which record what they asserted:

```php
$this->assertResponseAttributes($response, [
    'customers[0].firstName' => $customerTransfer->getFirstName(),
    'pagination.numFound' => static::SINGLE_MATCH_COUNT,
]);
```

Compare against the values of the fixture the test created, never against seed data. For a value the server mints, such as a UUID or a timestamp, use `assertResponseAttributesPresent()` instead. When the test ends, it fails if a required attribute was never asserted.

What counts as a required response attribute:

- Every `readable` property, including required `items` fields and one level of nested object properties. A deeper object counts as a presence path.
- Not the identifier: it is `data.id` and lives in the JSON:API envelope, outside the `attributes` object.
- Not relationship links.

A property the server cannot always populate opts out in its `.resource.yml` with `responseOptional: true`:

```yaml
updatedAt:
    readable: true
    responseOptional: true
    description: 'Set once the wishlist was changed after creation.'
```

Name the marked test with the fixed Then-clause `…ThenAllRequiredResponseAttributesAreReturned`, so the contract test of every operation can be found with one search. The gate keys on the attribute, not on the name, so renaming a test never drops its coverage.

## Validation coverage is per operation

Whether a constraint fires depends on the operation's validation groups. The truth set holds one entry per rule per input operation—`POST`, `PUT`, `PATCH`—whose groups intersect the constraint's groups. Both default to `Default`, mirroring Symfony.

For example, a wishlist name's `NotBlank` carries both the create and the update group, so `POST /wishlists` and `PATCH /wishlists/{uuid}` each need their own annotated test. A wishlist item's `sku` `NotBlank` carries only the create group, so it needs a `POST` test and no `PATCH` test.

## Responses come from the resource schema

The gate never invents an error response. Every status a resource schema declares under `openapiContext.responses` becomes one coverage item that a test must claim:

```yaml
- type: GetCollection
  uriTemplate: /abstract-products/{abstractProductSku}/abstract-product-image-sets
  description: 'Retrieve image sets of an abstract product'
  openapiContext:
      responses:
          200:
              description: 'Image sets of the abstract product returned.'
          404:
              description: 'No abstract product exists for the given SKU.'
```

An enforced operation that declares no responses at all is reported as a `SCHEMA DEFECT`, naming the `.resource.yml` to fix. So declaring your responses is the first step of adopting a resource, not an afterthought.

Validation coverage stays separate from this. A declared `422` demands one test for the status, and every constraint active on the operation additionally demands its own test.

### Do not declare a response the router cannot reach

A provider that answers `400` for a missing path segment is unreachable on a nested `uriTemplate`. The router never matches such a template with an empty segment, so a segment-less call falls through to the collection operation instead. Declaring that `400` creates a coverage item no test can ever satisfy.

Given a provider that guards against a missing `{attributeKey}`, the operation at `/product-management-attributes/{attributeKey}` must not declare `400`—a key-less call lands on `/product-management-attributes` instead. The same holds for every operation nested under a parent identifier, such as `{abstractProductSku}` or `{concreteProductSku}`.

Declare only the statuses a client can actually observe.

### Operations that cannot be asserted on

An item `GET` with no provider—neither on the operation nor on the resource—is classified as non-servable. With nothing to read, it only mints IRIs and answers `200 null`, so no integration test can assert on it. The gate reports these separately and does not count them as gaps.

An operation the resource schema marks with `internal: true` is unreachable on purpose. The gate reports it as internal and does not count it as a gap either.

## Enforce more dimensions

Uncovered operations, validation rules, and response attributes always fail the gate. The dimensions in the following table are computed and reported on every run, but they fail the gate and the test run only when you list them in `contract_coverage_enforced_dimensions`. This way you can adopt them one at a time:

<div class="width-100">

| DIMENSION | WHAT MUST BE COVERED | HOW A TEST CLAIMS IT |
|-----------|----------------------|----------------------|
| `error-codes` | Each error code that a response declares under `codes`. | `#[CoversApiOperation(..., status: 422, code: '3301')]` |
| `error-mappings` | Each entry of a registered Zed error mapping. | A declared code, or `notAnswered` in the resource schema. |
| `validation-evidence` | Runtime only: each `#[CoversApiValidation]` must be proven by a `422` response. | A `422` response that reports the rule for that attribute. |
| `request-attributes` | Each writable attribute of an input operation. | `#[CoversApiRequestAttributes]` |
| `includes` | Each declared include of a read operation. | `#[CoversApiIncludes]` |
| `ownership-scenarios` | Each operation that an ownership voter guards. | `#[CoversApiOperation(..., scenario: Scenario::FOREIGN_OWNER)]` |
| `non-empty-arrays` | Runtime only: every asserted response attribute needs a non-empty value. | A fixture with at least one element. |
| `openapi-example-replay` | Each resource with a servable operation. | `#[ReplaysOpenApiExamples]` on a replay test case. |
| `thrown-statuses` | Each error status that the processor or provider of an operation can throw. | Declare the status under `responses` of the operation. |
| `unconstrained-attributes` | Each typed writable attribute of an input operation needs a constraint. | A constraint on the operation, or an exclusion in the configuration. |

</div>

Enforce dimensions in `config/GlueStorefront/packages/spryker_api_platform.php`. Use `all` to enforce every dimension:

```php
$sprykerApiPlatform->contractCoverageEnforcedDimensions(['error-codes', 'request-attributes']);
```

A dimension that is not enforced lists its gaps under `Reported, not enforced (contract_coverage_enforced_dimensions)`, so they stay visible on every run. To see what enforcing a dimension costs, preview it. The preview widens the configured set and never narrows it:

```bash
vendor/bin/glue api:contract:coverage --enforce=request-attributes
```

Repeat `--enforce` for more than one dimension, or use `--enforce=all`. For a test run, set the environment variable `API_CONTRACT_COVERAGE_ENFORCE=error-codes,includes`.

Enforcing a dimension decides whether a *missing* test fails the build. It does not decide whether an *existing* declaration is checked. If a test uses `code`, `scenario`, `#[CoversApiRequestAttributes]`, `#[CoversApiIncludes]`, or `#[ReplaysOpenApiExamples]`, the test run always checks that the test proves it.

For example, when `includes` is not enforced:

- No test covers the `vouchers` include of `GET /carts/{uuid}`: the report lists the gap, and the build passes.
- A test declares `#[CoversApiIncludes('vouchers')]` but never requests `?include=vouchers`: the test fails.

The following checks also apply to declarations that your tests may already have, so they run only when you enforce their dimension:

<div class="width-100">

| DIMENSION | WHAT FAILS THE TEST WHEN ENFORCED |
|-----------|-----------------------------------|
| `validation-evidence` | A `#[CoversApiValidation]` that no `422` response proves. |
| `non-empty-arrays` | A required response attribute that the test asserts only as `[]` or `null`. |
| `error-codes` | A response with an error code that is missing from the `codes` of its status. A status without `codes` is not checked. |

</div>

For the list of all dimensions, see the table in [Enforce more dimensions](#enforce-more-dimensions).

### Declared error codes

A response lists the error codes it answers with under `codes` in the resource schema. The resource-level `commonErrorCodes` join every response of the resource that declares codes. For the syntax, see [Declaring responses and error codes](/docs/integrations/spryker-api/api-platform/resource-schemas.html#declaring-responses-and-error-codes).

Each code becomes one coverage item, for example `DELETE /carts/{cartId}/vouchers/{code} 422 code 3301`. A test claims it with `status` and `code`. This also covers the item of the status. Only a response that carries the code proves the claim:

```php
#[CoversApiOperation('DELETE', '/carts/{cartId}/vouchers/{code}', status: Response::HTTP_UNPROCESSABLE_ENTITY, code: '3301')]
```

When `error-codes` is enforced, a response fails the test if its status declares `codes` and the error code of the response is not one of them. A status without `codes` is not checked. The shared error codes of the API, such as `803` on the Storefront API, are accepted on every status that declares codes, and they need no test. See [Shared error codes](/docs/integrations/spryker-api/authenticating-and-authorization/security.html#shared-error-codes).

### Error mappings

A resource can register the Zed error mappings that it answers. The mapping resolves to the override of your project first:

```yaml
errorMappings:
  - source: 'Spryker\Glue\ShoppingListsRestApi\ShoppingListsRestApiConfig::getErrorIdentifierToRestErrorMapping'
    notAnswered:
      '1507': 'The validation of quantity rejects the value with 422 first.'
```

Each mapped code and status must be declared on an operation of a registering resource, or be listed under `notAnswered` with a reason. A `notAnswered` code that the mapping does not contain is stale.

### Validation evidence

When `validation-evidence` is enforced, each `#[CoversApiValidation]` needs a `422` response on its operation that reports the declared rule for the full path of the declared attribute. Only a structured violation counts. The error detail text is never read.

### Request attributes

Every writable attribute of an input operation must be sent by a successful request of a test. This includes the writable children of a nested value object, one level deep, and the fields of an `Assert\Collection`. `#[CoversApiRequestAttributes]` claims all attributes of the operation on the same method. Name paths to claim only some of them, so several tests can split the set:

```php
#[CoversApiOperation('POST', '/carts')]
#[CoversApiRequestAttributes('currency', 'priceMode')]
public function testGivenAPriceModeWhenPostCartThenItIsCreated(): void
```

A property that one operation ignores declares `writableOn: ['Post']` in the resource schema.

### Includes

Every declared include needs a test on each servable read operation of its resource, or on each operation type that its `includedOn` names. `#[CoversApiIncludes('vouchers')]` is proven by a successful request with `?include=vouchers` together with `assertIncludedRelationship()`, which checks the referenced IDs and their presence in `included`:

```php
#[CoversApiOperation('GET', '/carts/{uuid}')]
#[CoversApiIncludes('vouchers')]
public function testGivenACartWithAVoucherWhenGetCartWithIncludeThenTheVoucherIsIncluded(): void
{
    // ...
    $this->assertIncludedRelationship($response, 'vouchers', [$voucherCode]);
}
```

### Ownership scenarios

An operation whose security grants access through a voter attribute of `contract_coverage_ownership_security_attributes` needs a foreign-owner test. List the attributes in the configuration, for example `$sprykerApiPlatform->contractCoverageOwnershipSecurityAttributes(['CUSTOMER_OWNER']);`. The test claims the scenario:

```php
#[CoversApiOperation('GET', '/customers/{customerReference}/carts', status: Response::HTTP_FORBIDDEN, scenario: Scenario::FOREIGN_OWNER)]
```

The claim is proven only by an authenticated request that an access decision denied. A missing token or an unknown ID does not prove it.

### Non-empty arrays

An array that a test asserts as `[]` has no element, so the element paths of the array, for example `discounts[].code`, are not required from that test. A test with a fixture that has an element proves them. When `non-empty-arrays` is enforced, an attribute that a test asserts only as `[]` or `null` no longer counts as asserted.

### Example replay

A replay test case sends the generated example of every servable operation of the resources that it names. It fails on a `5xx` response. A `4xx` response is correct for a placeholder value. Extend `SprykerTest\ApiPlatform\Test\AbstractOpenApiExampleReplayTestCase`, name the resources in `#[ReplaysOpenApiExamples]`, and fill the path variables, headers, and fixture values in `createReplayContext()`:

**Storefront API**

```php
#[ReplaysOpenApiExamples('wishlists', 'wishlist-items')]
class WishlistsOpenApiExampleReplayStorefrontApiIntegrationTest extends AbstractOpenApiExampleReplayTestCase
{
    protected function createReplayContext(ApiOperation $operation): OpenApiExampleReplayContext
    {
        $customerTransfer = $this->tester->haveCustomer();
        $this->tester->actingAsCustomer($customerTransfer);

        $wishlistUuid = $this->tester->haveWishlist([
            WishlistTransfer::FK_CUSTOMER => $customerTransfer->getIdCustomer(),
        ])->getUuidOrFail();
        $sku = $this->tester->haveProduct()->getSkuOrFail();
        $isWishlistItemOperation = str_contains($operation->uriTemplate, '/wishlist-items');

        return new OpenApiExampleReplayContext(
            uriVariables: [
                'wishlistUuid' => $wishlistUuid,
                'uuid' => $isWishlistItemOperation ? $sku : $wishlistUuid,
            ],
            bodyAttributeOverrides: $isWishlistItemOperation ? [WishlistItemTransfer::SKU => $sku] : [],
        );
    }
}
```

Every path variable of the replayed operations needs a value. Without one, the replay throws a `LogicException`. The sample does not add the product to the wishlist, so `PATCH` and `DELETE` of a wishlist item get a `4xx` response. To replay their success path, add the item in `createReplayContext()` first.

The request body comes from the `openapiContext.example` of the writable properties, and the query from the parameter examples. To skip an operation, return `OpenApiExampleReplayContext::skip('reason')`.

**Backend API**

The test case replays Storefront API resources by default. To replay Backend API resources, override two constants in your test class:

```php
protected const string API_TYPE = 'Backend';

protected const string DEFAULT_BASE_URL = 'http://glue-backend.eu.spryker.local';
```

Set `DEFAULT_BASE_URL` to the Backend API host of your project.

### Thrown statuses

Every error status that the processor or provider of an operation can throw must be declared on that operation in the resource schema. The gate reads the statuses from the source code and runs nothing:

- A processor that extends `AbstractProcessor` must declare what its `processPost()`, `processPatch()`, or `processDelete()` can throw.
- A provider that extends `AbstractProvider` adds what `provideItem()` or `provideCollection()` can throw to every operation that reads. These are all operations except `POST` and operations with `read: false`.
- A processor or provider that implements `process()` or `provide()` itself must declare all statuses on every operation that it serves.

A status counts when the method, or a method it calls, throws an HTTP exception with a status that the gate can read. An `AccessDeniedException` counts as `403`. A status that is only known at runtime is not followed.

An item has the form `<dispatch key> <status>`, for example `PATCH /carts/{uuid} 400`. No test claims it. To cover it, declare the status under `responses` of the operation. If the status can never be answered, remove the `throw` instead.

### Unconstrained attributes

A writable attribute with a typed value, such as a date or a closed set of values, needs a constraint on every input operation that accepts it. Otherwise a client can write any string into it. An attribute counts as typed when:

- its property is a `DateTimeInterface`,
- its `openapiContext` declares an `enum` or a `format`,
- its name is `store`, `currency`, `priceMode`, or `locale`, or
- its name reads as a date, such as `validFrom`, `validTo`, or a name that ends in `Date` or `At`.

Any constraint whose validation groups are active on the operation covers it. To exclude an attribute on every operation, list it as `<resource>.<attribute path>` in `contract_coverage_excluded_unconstrained_attributes`. An entry that names no typed writable attribute is reported as stale:

```php
$sprykerApiPlatform->contractCoverageExcludedUnconstrainedAttributes(['carts.priceMode']);
```

## Temporarily accept known gaps

Sometimes an item stays uncovered because of a bug that is not fixed yet, for example an include that is never loaded. Who fixes the bug depends on where it is: you fix bugs in the resources of your project, and Spryker fixes bugs in the resources of Spryker modules. Until the fix is available, list the item under its dimension in `contract_coverage_baseline` and describe the bug in plain language. You can then enforce the dimension while the bug is open:

```php
$sprykerApiPlatform->contractCoverageBaseline([
    'includes' => [
        'GET /store-locations  include opening-hours' => 'The opening-hours include is not loaded on the collection.',
    ],
    'non-empty-arrays' => [
        'GET /store-locations/{uuid}  services' => 'The services of a store location are always empty.',
    ],
]);
```

- The key is the item as the report prints it under the gaps of the dimension. Operations, validation rules, and response attributes take no baseline.
- A baselined item does not fail its dimension. The report lists it apart from the gaps, with its reason.
- An entry fails the gate when a test covers its item, so remove the entry when the bug is fixed and a test covers the item. For a bug in a Spryker module, this is after you update to the version with the fix.
- Describe the bug in the reason, not a ticket. Write a `%` in a reason as `%%`.

## Guarantees

Declarations are verified, not claimed. The base test case records every operation a booted request actually matches, and fails the test when a declared operation was never dispatched. It also records every response attribute the assertion helpers read, and fails a `CoversApiRequiredResponseAttributes` test that left a required one unasserted. You cannot annotate an operation your test does not exercise, nor claim a response contract it does not assert.

Every response has a valid JSON:API envelope. The base test case checks every response a test produced for the `type` and the `self` link of each resource object, and for a non-empty `id` on each one whose resource declares an identifier. A resource that marks no property with `identifier: true`, such as an action endpoint or a singleton, may answer without an `id`.

Enforced resources have no gaps. The report diffs the generated `#[ApiResource]` classes against the collected annotations and fails the build on any uncovered operation, validation rule, or required response attribute, and on any stale claim that points at something the schema no longer defines.

## Run the report

```bash
GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue api:contract:coverage
```

The command measures the API type of the application it runs in, so `GLUE_APPLICATION` selects the gate: `GLUE_STOREFRONT` checks the generated Storefront resources against the `StorefrontApi` suites, and `GLUE_BACKEND` checks the generated Backend resources against the `BackendApi` suites.

The command prints one counter line each for operations, validation rules, and response attributes, followed by the uncovered and stale entries, the non-servable and internal operations, and any schema defects. It exits non-zero when the gate fails. Add `-v` to list every covered entry.

Narrow it to what you are working on with `--module` or `-m`. Casing, separators, and a trailing plural are all ignored, so the module name and the resource short name both work:

```bash
vendor/bin/glue api:contract:coverage -m Wishlist                      # the wishlists resource
vendor/bin/glue api:contract:coverage -m WishlistItems                 # the wishlist-items resource
vendor/bin/glue api:contract:coverage -m wishlists -m wishlist-items   # both
```

Matching is exact once normalized, so `-m Wishlist` selects `wishlists` only and does not pull in `wishlist-items`. A filter naming no known resource fails the command and lists what is selectable, so a typo cannot quietly report on nothing.

Narrowing changes only what the run enforces. Stale claims are still measured against every generated resource.

Use `--enforce` to preview a dimension as enforced. See [Enforce more dimensions](#enforce-more-dimensions).

### Prerequisites

The command is development-only, because it reads the coverage annotations off your test suites. Each application registers it in its `config/Glue*/packages/spryker_api_platform.php`, and only when development console commands are enabled:

```bash
DEVELOPMENT_CONSOLE_COMMANDS=1
```

It also needs the resources of the measured API type generated first:

```bash
GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue api:generate
GLUE_APPLICATION=GLUE_BACKEND vendor/bin/glue api:generate
```

`api:generate` is a Glue console command, so use `vendor/bin/glue` and not `vendor/bin/console`.

The check itself is boot-free—it reflects generated classes and test attributes, and reads no database.

## In CI

The `API Platform Tests` job runs the gate once per API type, right after it generates the resources, and writes the gaps to the run summary, so a failure is readable without expanding the step:

```yaml
- name: Validate API Platform contract coverage (Storefront)
  env:
      GLUE_APPLICATION: GLUE_STOREFRONT
  run: vendor/bin/glue api:contract:coverage --summary-out "$GITHUB_STEP_SUMMARY"

- name: Validate API Platform contract coverage (Backend)
  env:
      GLUE_APPLICATION: GLUE_BACKEND
  run: vendor/bin/glue api:contract:coverage --summary-out "$GITHUB_STEP_SUMMARY"
```

For running the suites themselves, see [Test API Platform resources](/docs/integrations/spryker-api/api-platform/testing.html).

## Scope

Both resources and tests are discovered automatically, so adding a test never requires editing the tool. Coverage is enforced for every generated resource of the measured API type. A project takes a resource out of the gate by naming it in the application's own `config/Glue*/packages/spryker_api_platform.php`:

```php
$sprykerApiPlatform->contractCoverageExcludedResources(['some-resource']);
```

Each application compiles its own container, so the Storefront and Backend lists are independent. A short name both API types share, such as `customers`, can be enforced in one and excluded in the other. A name that matches no generated resource fails the gate, so an exclusion cannot outlive the resource it was written for.

The exclusion covers all three dimensions: excluding a resource drops its operations, validation rules, and response attributes from the gate together.

### Tests in module directories

The gate reads the annotations of the `tests` directory of the project. It also reads the API tests of modules in the source directories of the configuration, for example `src/SprykerFeature`. For each module, it looks for test namespace directories in `tests/<namespace>/Glue`, so a feature module can keep its own API tests and still count toward coverage.

## Adopt a resource

Adopting an excluded resource means:

1. Declare the resource's real responses under `openapiContext.responses` in its `.resource.yml`.
2. Add the annotated tests that cover its servable operations, validation rules, and required response attributes.
3. Remove the resource from `contractCoverageExcludedResources()`.

Check the resource on its own while you work, then run the gate unfiltered to prove the adoption left nothing else uncovered:

```bash
vendor/bin/glue api:contract:coverage -m <resource>
vendor/bin/glue api:contract:coverage
```
