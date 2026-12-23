---
title: Resource schemas
description: Understanding API Platform resource schema definitions in Spryker.
last_updated: Dec 22, 2026
template: concept-topic-template
related:
  - title: Integrate API Platform
    link: docs/integrations/spryker-api/migrate-from-glue-to-api-platform/integrate-api-platform.html
  - title: Security
    link: docs/integrations/spryker-api/authenticating-and-authorization/security.html
  - title: API Platform documentation
    link: https://api-platform.com/docs/
redirect_from:
  - /docs/dg/dev/architecture/api-platform/resource-schemas.html
  - /docs/dg/dev/architecture/api-platform/schemas-and-resource-generation
---

This document explains how to define API Platform resource schemas in Spryker.

## Schema file structure

API Platform uses YAML files to define resource schemas. Resource schemas describe the structure, operations, and behavior of your API resources.

### Schema location

Resource schemas must be placed in the `resources/api/{api-type}/` directory within your module:

```MARKDOWN
src/
├── Spryker/
│   └── {Module}/
│       └── resources/
│           └── api/
│               ├── storefront/
│               │   └── resource-name.resource.yml
│               └── backend/
│                   └── resource-name.resource.yml
├── SprykerFeature/
│   └── {Feature}/
│       └── resources/
│           └── api/
│               └── backend/
│                   └── resource-name.resource.yml
└── Pyz/
    └── Glue/
        └── {Module}/
            └── resources/
                └── api/
                    └── backend/
                        └── resource-name.resource.yml
```

## CodeBucket resources

API Platform supports CodeBucket-specific resource variants that are resolved at runtime based on the `APPLICATION_CODE_BUCKET` environment constant. A variant keeps the same file name as the base schema but lives in a separate variant module directory—for example, `StoresApiEU`—and sets the `codeBucket:` property inside the schema file. The generator produces one class per variant following the `{ResourceName}{CodeBucket}{ApiType}Resource` pattern, and the base resource is used when no matching variant exists. For file naming, class naming, URL behavior, and implementation examples, see [CodeBucket support](/docs/integrations/spryker-api/api-platform/code-buckets.html).

## Resource schema syntax

### Minimal example

```yaml
resource:
  name: Products
  shortName: products
  description: "Product resource"

  operations:
    - type: Get
    - type: GetCollection

  properties:
    id:
      type: integer
      writable: false
      identifier: true

    name:
      type: string
```

{% info_block infoBox "shortName convention" %}

`shortName` is the JSON:API `type` field for the resource and is used as the public URL segment. Use **lowercase kebab-case**, plural for noun-style resources (`products`, `addresses`, `abstract-product-prices`) and singular for action-style endpoints (`catalog-search`, `cart-reorder`). Multi-word names are always hyphenated. This matches every shipped resource in the platform.

{% endinfo_block %}

### Complete example with all options

```yaml
# yaml-language-server: $schema=../../../../../vendor/spryker/api-platform/resources/schemas/api-resource-schema-v1.json

resource:
  # Resource identification
  name: Customers                    # Internal name (used for schema merging)
  shortName: customers               # URL name (becomes /customers); JSON:API type field
  description: "Customer resource"   # OpenAPI description

  # State providers and processors
  provider: "Pyz\\Glue\\Customer\\Api\\Backend\\Provider\\CustomerBackendProvider"
  processor: "Pyz\\Glue\\Customer\\Api\\Backend\\Processor\\CustomerBackendProcessor"

  # Pagination configuration
  paginationEnabled: true
  paginationItemsPerPage: 10
  paginationMaximumItemsPerPage: 100
  paginationClientEnabled: true
  paginationClientItemsPerPage: true

  # JSON:API `included` array ordering — see "Sort priority for included resources"
  includedSortPriority: 0

  # Security
  security: "is_granted('ROLE_ADMIN')"
  securityPostDenormalize: "is_granted('EDIT', object)"

  # Operations
  operations:
    - type: Post                     # Create new resource
    - type: Get                      # Get single resource
    - type: GetCollection            # Get collection with pagination
    - type: Put                      # Replace entire resource
    - type: Patch                    # Update partial resource
    - type: Delete                   # Delete resource

  # Relationships — see Relationships article for full reference
  includes:
    - relationshipName: addresses
      targetResource: CustomersAddresses
      uriVariableMappings:
        customerReference: customerReference

  # Properties
  properties:
    idCustomer:
      type: integer
      description: "The unique identifier of the customer."
      writable: false                # Read-only property
      readable: true                 # Include in responses (default: true)

    email:
      type: string
      description: "The email address."
      required: true                 # Required for all operations
      openapiContext:
        example: "john@example.com"
        format: "email"

    firstName:
      type: string
      description: "First name."
      openapiContext:
        example: "John"
        minLength: 1
        maxLength: 100

    status:
      type: string
      description: "Customer status."
      openapiContext:
        example: "active"
        schema:
          enum: ["active", "inactive", "pending"]

    customerReference:
      type: string
      description: "Unique customer reference."
      writable: false
      identifier: true               # Use as URL identifier instead of @id

    dateOfBirth:
      type: string
      description: "Date of birth."
      openapiContext:
        format: "date"
        example: "1990-01-01"

    isActive:
      type: boolean
      description: "Active status."
      default: true

    creditLimit:
      type: number
      description: "Credit limit."
      openapiContext:
        format: "float"
        example: 5000.00
```

## Property types

### Supported types

<div class="width-100">

| Type | PHP Type | Example | Description |
|------|----------|---------|-------------|
| `string` | `string` | `"John"` | Text values |
| `integer` | `int` | `42` | Whole numbers |
| `number` | `float` | `3.14` | Decimal numbers |
| `boolean` | `bool` | `true` | True/false values |
| `array` | `array` | `["a", "b"]` | Lists of values. Add an `items` sibling to publish a typed element schema instead of an untyped array — see [Object collections](#object-collections) and [Typed collections in the published contract](/docs/integrations/spryker-api/api-platform/typed-collections.html). |
| `object` | `object` | `{"key": "value"}` | Strictly typed nested objects — generates a typed companion class. See [Typed nested objects](#typed-nested-objects). A project can also share one shape across resources with a [canonical nested object](#project-defined-canonical-nested-objects). |
| `map` | `array` | `{"key": "value"}` | Free-shape associative payloads documented via `openapiContext`. Stored as PHP `array` and rendered as `type: object` in the OpenAPI specification. |
| `mixed` | `mixed` | any | Use only when the payload genuinely has no fixed shape and cannot be described via `openapiContext`. |

</div>

Use `map` when the payload is a structured JSON object whose schema you want to describe via
`openapiContext` rather than a strongly typed PHP class. This is the recommended type whenever a
request or response body is a JSON object with a known shape but no dedicated class — it
keeps the property typed as a simple `array` in PHP while still producing rich OpenAPI metadata
and a working "Try Out" body in Swagger UI. See
[Documenting nested properties for OpenAPI and Swagger UI](#documenting-nested-properties-for-openapi-and-swagger-ui)
for the full pattern.

When you do want a strongly typed class for the payload — so PHP enforces the field set and the
OpenAPI document publishes a named component schema — use `type: object` with nested
`properties:` instead. See [Typed nested objects](#typed-nested-objects).

### Property attributes

#### writable

Controls if property can be sent in requests (POST/PUT/PATCH):

```yaml
password:
  type: string
  writable: true    # Can be sent in requests
  readable: false   # Not included in responses
```

A property with `writable: false` is marked `readOnly` in the generated schema and is left out of every request body, because OpenAPI defines a read-only property as response-only. A resource whose properties are all read-only — an action endpoint addressed by its URI — documents the bare JSON:API envelope with no `attributes` member.

#### groups

Serialization groups scope a property to particular write operations. An operation accepts the property only when its `denormalizationContext.groups` names one of the property's groups, and with `disable_json_schema_serializer_groups: false` the same groups shape the documented request body:

```yaml
operations:
  - type: Post
    denormalizationContext:
      groups: ['customers:write', 'customers:write:create']
      disable_json_schema_serializer_groups: false
  - type: Patch
    denormalizationContext:
      groups: ['customers:write']
      disable_json_schema_serializer_groups: false

properties:
  email:
    type: string
    groups: ['customers:write']
  sendRegistrationToken:
    type: boolean
    groups: ['customers:write:create']   # accepted when creating a customer only
```

Use this for a property that only one write operation accepts, such as a flag that has meaning at registration only. Without it, the property is documented and accepted on every write operation.

{% info_block warningBox "Cover the writable surface with tests" %}

A property outside an operation's groups is dropped silently by the serializer, with no error. Every writable property therefore needs a group: if you forget one, the property stops being writable and nothing reports it.

{% endinfo_block %}

#### readable

Controls if property is included in responses:

```yaml
idCustomer:
  type: integer
  writable: false   # Cannot be modified
  readable: true    # Included in responses
```

#### identifier

Marks property as URL identifier:

```yaml
customerReference:
  type: string
  identifier: true  # URL becomes /customers/{customerReference}
```

In a JSON:API response, the identifier is what fills `data.id`. It is therefore not an attribute, and combining `identifier: true` with `readable: false` keeps it out of the `attributes` block:

```yaml
uuid:
  type: string
  identifier: true
  readable: false
  writable: false
```

That combination is what reproduces the legacy Glue response shape, where the UUID appears as `data.id` and never inside `attributes`. Leave `readable` at its default and the same value is serialized twice—once as `data.id` and once as an attribute—which is a breaking change for clients that were written against the legacy shape.

#### required

Makes property mandatory (use validation schemas for detailed rules):

```yaml
email:
  type: string
  required: true    # Must be present
```

#### responseOptional

Exempts a readable property from the required-response-attribute check of the [contract coverage gate](/docs/integrations/spryker-api/api-platform/contract-coverage.html), because the server cannot always populate it. It describes the response contract and is independent of the request-side `required` flag:

```yaml
updatedAt:
  type: string
  readable: true
  responseOptional: true   # Absent until the resource is first changed
```

#### default

Sets default value:

```yaml
isActive:
  type: boolean
  default: true     # Defaults to true if not provided
```

#### allowWhitespace

API Platform trims leading and trailing whitespace from every string value that a client sends in `data.attributes` of the request body. This includes strings in nested objects and lists. The trimming runs after deserialization and before validation, so your constraints see the trimmed value. Values that the client did not send and values in responses are not changed.

Set `allowWhitespace: true` on a property to keep the submitted value as sent. Use it when leading or trailing whitespace is meaningful, for example in a password:

```yaml
password:
  type: string
  allowWhitespace: true   # The value is validated and stored exactly as sent
  writable: true
  readable: false
```

The flag covers the whole subtree of the property. Do not set it on a property inside the `items` of a list: list items are not inspected, so the flag would have no effect, and `api:generate` rejects it. Set it on the list property instead.

#### syntheticIdentifier

A resource that represents a single fixed object, for example a payment initialization, has no real identifier. API Platform still needs an identifier property to build the IRI of the resource. To reproduce the Glue REST behavior, set the identifier property to the short name of the resource in your provider or processor. The response then carries `data.id: null`. Also mark the property with `syntheticIdentifier: true`, so that the [contract coverage](/docs/integrations/spryker-api/api-platform/contract-coverage.html) check does not demand an `id`. The flag alone does not change the response.

```yaml
paymentId:
  type: string
  identifier: true
  syntheticIdentifier: true
  writable: false
```

#### collectionOnly and itemOnly

Some properties exist in only one response shape. Mark them so the contract coverage check does not demand them from the other shape:

- `collectionOnly: true` marks a property that only the response of a collection operation carries, for example pagination metadata. Tests of item operations do not have to cover it.
- `itemOnly: true` marks a property that only the response of an item operation carries. Use it when the collection answers a summary and the detail read answers the full resource. Tests of collection operations do not have to cover it.

```yaml
pagination:
  type: array
  readable: true
  writable: false
  collectionOnly: true
```

The three flags `syntheticIdentifier`, `collectionOnly`, and `itemOnly` describe the response contract only. They do not change what the API returns.

## Typed nested objects

A property declared as `type: object` with its own nested `properties:` block generates a
dedicated, strongly typed companion class — not an untyped array. The generator emits one PHP
class per nested object, types the parent property to that class, and publishes a full
field-by-field schema in the OpenAPI document. The serializer hydrates the nested object from the
same JSON payload, so the response on the wire is identical to the array-based form it replaces.

This is the strongly typed counterpart to the `map` pattern described in
[Documenting nested properties for OpenAPI and Swagger UI](#documenting-nested-properties-for-openapi-and-swagger-ui):
`map` documents a nested object while keeping it a plain PHP `array`; `type: object` promotes it
to a real class whose shape is enforced by PHP's type system.

### Why use it

- **Type safety in PHP.** The parent property is typed to the generated class (for example,
  `?CartsTotalsStorefrontObject`) instead of `array`, so providers and processors get IDE
  autocompletion and the language enforces the field set.
- **Precise OpenAPI schema.** Each sub-field carries its own `type`, `description`, and `example`,
  so the OpenAPI document and Swagger UI render the object as a named component schema instead of
  an opaque `object`.
- **No runtime contract change.** Because the serializer denormalizes the typed object from the
  same keys, migrating a property from `array`/`map` to `type: object` leaves the JSON response
  unchanged — only the generated PHP and the published schema improve.

### When to use which type

<div class="width-100">

| Use | When |
|-----|------|
| `type: object` (with `properties`) | The payload has a **stable, known shape** you want enforced as a PHP class — for example, cart and order `totals`, or a quote-request `customer`. |
| `type: map` (with `openapiContext`) | The shape is known and worth documenting, but you do **not** want a dedicated PHP class — for example, payloads aggregated from several transfer objects, or PSP-specific responses. See [Documenting nested properties for OpenAPI and Swagger UI](#documenting-nested-properties-for-openapi-and-swagger-ui). |
| `type: mixed` | The payload genuinely has **no fixed shape** and cannot be described via `openapiContext`. |

</div>

### How to declare it

Give the property `type: object` and nest its fields under `properties:`. Sub-fields accept the
same attributes as top-level properties (`type`, `description`, `openapiContext`, `nullable`,
`serializedName`, `serializedPath`):

```yaml
totals:
    type: object
    readable: true
    writable: false
    required: false
    description: 'Calculated cart totals in cents.'
    properties:
        subtotal:
            type: integer
            description: 'Items × prices before any discount/tax.'
            openapiContext: { example: 16058 }
        grandTotal:
            type: integer
            description: 'What the customer pays.'
            openapiContext: { example: 14601 }
        priceToPay:
            type: integer
            description: 'Grand total adjusted for any pre-paid amount (e.g. gift cards).'
            openapiContext: { example: 14601 }
```

### Generated output

For a `Carts` resource with the `totals` property above, the generator:

1. Types the property on the resource class:

   ```php
   public ?CartsTotalsStorefrontObject $totals = null;
   ```

2. Writes a companion class in the `Generated\Api\{ApiType}\{ResourceName}\` namespace (a
   sub-namespace named after the owning resource, alongside the resource class in
   `Generated\Api\{ApiType}\`). The class is `final`, carries **no** `#[ApiResource]` attribute —
   it is an embedded value object, not a routed resource — and exposes the typed sub-fields plus
   their accessors:

   ```php
   namespace Generated\Api\Storefront\Carts;

   use ApiPlatform\Metadata\ApiProperty;

   final class CartsTotalsStorefrontObject
   {
       #[ApiProperty(description: 'Items × prices before any discount/tax.', openapiContext: ['example' => 16058])]
       public ?int $subtotal = null;

       #[ApiProperty(description: 'What the customer pays.', openapiContext: ['example' => 14601])]
       public ?int $grandTotal = null;

       #[ApiProperty(description: 'Grand total adjusted for any pre-paid amount (e.g. gift cards).', openapiContext: ['example' => 14601])]
       public ?int $priceToPay = null;

       // Getters, setters, toArray(), fromArray() …
   }
   ```

The companion class name is `{ResourceName}{PropertyPath}{ApiType}Object` — the resource's
normalized name, the capitalized property path, the API type, and the `Object` suffix (contrast
the routed resource class itself, which keeps the `Resource` suffix). It lives in the
`Generated\Api\{ApiType}\{ResourceName}` sub-namespace. So `Carts` + `totals` on the storefront API
becomes `Generated\Api\Storefront\Carts\CartsTotalsStorefrontObject`; a checkout `billingAddress`
becomes `Generated\Api\Storefront\Checkout\CheckoutBillingAddressStorefrontObject`.

{% info_block infoBox "Imports in companion classes" %}

Companion classes import only the attributes they actually use (`ApiProperty`, `SerializedName`,
`SerializedPath`). An attribute referenced without its `use` statement would resolve to a
non-existent class in the `Generated` namespace and break attribute reflection at runtime, so the
generator never emits an unused import.

{% endinfo_block %}

### Nested objects within objects

Objects can nest to any depth. Each level generates its own class, named by concatenating the
property path onto the resource name. For example:

```yaml
totals:
    type: object
    properties:
        tax:
            type: object
            properties:
                amount:
                    type: integer
                    description: 'Tax amount in cents.'
                    openapiContext: { example: 1457 }
```

on the storefront `Carts` resource generates a `CartsTotalsStorefrontObject` class with
`public ?CartsTotalsTaxStorefrontObject $tax = null;`, plus a separate
`CartsTotalsTaxStorefrontObject` class with `public ?int $amount = null;` (both in the
`Generated\Api\Storefront\Carts` namespace). A deeper path simply keeps concatenating — an agent
quote-request resource's `shownVersion.cartTotals` object becomes
`AgentQuoteRequestsShownVersionCartTotalsStorefrontObject`.

### Object collections

A `type: array` property whose `items:` are themselves a typed object (`type: object` with nested
`properties:`) generates a value-object class for the element type. The class is named after the
**pluralized** field segment — `{ResourceName}{PluralField}{ApiType}Object` — and the parent
property stays a PHP `array` carrying a `@var array<…>` docblock so the serializer denormalizes
each element into the generated class:

```yaml
# carts.resource.yml — a list of typed customer objects
customer:
    type: array
    items:
        type: object
        properties:
            firstName: { type: string }
            email:     { type: string }
```

On the storefront `Carts` resource this generates `CartsCustomersStorefrontObject` (the field
`customer` pluralized to `Customers`) as the element type, and types the property as
`array<\Generated\Api\Storefront\Carts\CartsCustomersStorefrontObject>`.

In the published contract, the property becomes `"type": "array"` with an `items` reference to the
generated element schema, which API Platform registers in the same document. Without an `items` block,
the property publishes as a bare array with no element description.

{% info_block warningBox "Typing an existing list is a backward-compatibility decision" %}

Generated value objects copy only the fields you declare, so adding an `items` block to a list that is
already part of a released response silently drops every payload key missing from `items.properties`.
Check a real payload first — see
[Typed collections in the published contract](/docs/integrations/spryker-api/api-platform/typed-collections.html).

{% endinfo_block %}

### Per-resource validation lifting

Each typed nested object gets its **own** value-object class, so validation you authored the
array-shaped way — an `Assert\Collection` on the object property in the resource's
`{resource-name}.validation.yml` — would reject the denormalized object value with a 422
(`This value should be of type array`). The generator resolves this automatically: for a writable
object property it **lifts** the `Collection.fields` constraints off the property and onto the
matching fields of that resource's value object, and emits a plain `#[Assert\Valid]` cascade
(carrying the operation groups) on the property instead of the `Collection`.

You keep authoring validation exactly as before — write the `Collection` against the object
property:

```yaml
# checkout-data.validation.yml
post:
    customer:
        - Optional:
              constraints:
                  - Collection:
                        allowExtraFields: true
                        fields:
                            email:
                                - NotBlank: { message: 'Email is invalid.' }
                                - Email:    { message: 'Email is invalid.' }
```

The lifted constraints are re-grouped through the resource's own operation groups (so this
`checkout-data` `customer.email` rule stays in the `checkout-data:create` group) and attached to
the value object's `email` field; the `customer` property itself carries only `#[Assert\Valid]`.
Each resource's value object is validated independently — there is **no** cross-resource union,
because every resource has its own value-object class. A property whose object is not writable, or
a plain list property that is not a typed object collection, keeps its array-shaped `Collection` —
only writable typed-object properties are lifted.

#### `allowMissingFields`

A `Collection` with `allowMissingFields: true` (for example, a checkout `billingAddress` referenced
only by id) tolerates absent keys. On a value object an absent field denormalizes to `null`, so the
generator relaxes presence constraints when lifting: each `NotBlank` gains `allowNull: true` and
each `NotNull` is dropped — an absent field passes, a present-but-empty one still fails.

### Cross-module field contribution

Because each resource owns its value-object class, a nested object's fields can still be
contributed from several modules — this is how you keep the dependency direction correct, with
each field declared in its owning module. Multiple modules ship a same-named `*.resource.yml`
fragment for the same resource, and the schema merger **deep-merges nested object `properties`**
(and `items.properties` for collections) rather than letting a later fragment's nested block
replace an earlier one.

For example, both `DiscountsRestApi` and `ProductOptionsRestApi` add fields to the cart-items
`calculations` object:

```yaml
# DiscountsRestApi — cart-items.resource.yml
resource:
    name: CartItems
    properties:
        calculations:
            type: object
            properties:
                discountTotal: { type: integer }

# ProductOptionsRestApi — cart-items.resource.yml
resource:
    name: CartItems
    properties:
        calculations:
            type: object
            properties:
                productOptionTotal: { type: integer }
```

The merged `calculations` object carries **both** `discountTotal` and `productOptionTotal`, and a
single `CartItemsCalculationsStorefrontObject` value object is generated for it. This deep merge —
not a shared class — is how identically-named objects accumulate fields across modules while each
resource keeps its own independent request/response shape.

#### Conflicting shapes fail generation

Deep merge only applies when the contributors agree on the shape. When one contributor declares a
property as a typed object (`type: object` with `properties`) or an object collection (`type: array`
with `items.properties`) and another declares the **same** property as something structurally
different — a `map`, a scalar, a plain array, or an object without `properties` — a silent
last-wins merge would drop either the typed value object or the plain field. Instead, generation
**fails with an error** that names the property and both contributing source files:

```text
Conflicting shapes for property "calculations": .../DiscountsRestApi/.../cart-items.resource.yml
declares it as a typed object (`type: object` with `properties`), but
.../project/.../cart-items.resource.yml declares it as `type: map`. ...
```

This applies both within a layer and across layers (project overrides feature overrides core). The
usual cause is a project fragment that still declares a property as `type: map`/`array` while a core
module has since promoted it to a typed object — convert the project fragment to the typed form.
Same-shape overrides (object + object, collection + collection) still deep-merge, and attribute-only
overrides (an override that sets, for example, `writable: false` without re-declaring `type`) merge
as before.

If you deliberately intend to re-shape an inherited property — for example, collapse a core typed
object back into a `map`, or replace it wholesale rather than extend it — set `replace: true` on the
overriding declaration. It takes your declaration wholesale (the inherited one is discarded),
suppresses the conflict guard, and is stripped from the generated output:

```yaml
# project cart-items.resource.yml — deliberately override the core shape
calculations:
    type: map
    replace: true
```

## Project-defined canonical nested objects

[Typed nested objects](#typed-nested-objects) generate one value-object class **per resource
property**: a `billingAddress` on the checkout resource and a `shippingAddress` on the order
resource each get their own independent class, even when both describe the same real-world shape.
That keeps each resource self-contained, but it also means the same address shape is authored and
maintained in several places.

A **canonical nested object** lets a project define that shared shape **once** and have it flow
into every resource property that opts in. All the opting-in properties then collapse onto a single
generated class — `Generated\Api\{ApiType}\{Object}` (for example, `Generated\Api\Storefront\Address`) —
instead of a per-resource companion class.

This is a pure project opt-in. With no canonical object files present, generation is byte-for-byte
identical to the default per-resource behavior described above — nothing changes until a project
adds its first `*.object.yml`.

### File location and naming

Canonical objects live in a **dedicated, reserved subdirectory literally named `objects/`** inside the per-`apiType` resource directory. The directory name is always `objects` — it is never named after a resource or module. This is distinct from resource definition files, which live directly in the `apiType` directory:

```text
resources/api/storefront/
├── checkout.resource.yml          # a resource definition
├── checkout.validation.yml        # its validation
└── objects/                       # reserved dir — canonical objects only
    ├── address.object.yml
    └── address.object.validation.yml
```

Only `*.object.yml` and `*.object.validation.yml` files belong in `objects/`. Resource files (`*.resource.yml`) are placed directly in the per-`apiType` directory, never inside `objects/`.

The `<dashed-name>.<kind>.yml` naming pattern is the same for both file types — only the kind word differs. `address.object.yml` is the canonical-object analog of `checkout.resource.yml`, and `address.object.validation.yml` is the analog of `checkout.validation.yml`. The `object` versus `resource` word identifies the artifact kind, not a different naming scheme.

Full path patterns:

```text
resources/api/<apiType>/objects/<dashed-name>.object.yml
resources/api/<apiType>/objects/<dashed-name>.object.validation.yml   # optional, see Validation
```

For example, on the storefront API:

```text
src/Pyz/resources/api/storefront/objects/address.object.yml
src/Pyz/resources/api/storefront/objects/address.object.validation.yml
```

The file name uses a dashed (kebab-case) object name, while `object.name` **inside** the file is
CamelCase. The CamelCase `object.name` is the contract: it must exactly match the `objectName:`
join tag declared on the resource properties that want this shape (see [The `objectName` join
tag](#the-objectname-join-tag)).

### Central directory

A project may keep canonical object files in one central location instead of (or in addition to) the per-module `objects/` directories. Both locations are scanned simultaneously.

Configure the central directory via the Symfony bundle config node `spryker_api_platform.canonical_object_search_directories`, keyed by API type. Relative paths resolve against the project root; `%kernel.project_dir%` is also supported:

```yaml
# config/packages/spryker_api_platform.yaml
spryker_api_platform:
    canonical_object_search_directories:
        storefront:
            - '%kernel.project_dir%/config/api/objects/storefront'
```

The same `*.object.yml` / `*.object.validation.yml` naming rules apply. Files in a central directory are always treated as the **project** layer, so they participate in the standard `project > feature > core` merge precedence.

Defining the same `objectName` more than once within the same layer — for example, one module file and one central-directory file both at project layer — is a fail-loud error: generation aborts with an `ApiSchemaGenerationException` naming both source files. The same name across different layers is fine — that is the normal override.

### File format

The file contains a single top-level `object:` key:

```yaml
# address.object.yml
object:
    name: Address                                   # CamelCase; matches `objectName: Address` on resource properties
    properties:
        salutation: { type: string, description: 'Address salutation.', example: 'Mr' }
        firstName:  { type: string, description: 'First name.', example: 'Jane' }
        lastName:   { type: string, description: 'Last name.', example: 'Doe' }
        address1:   { type: string, description: 'Street name.', example: 'Julie-Wolfthorn-Straße' }
        zipCode:    { type: string, description: 'ZIP / postal code.', example: '10115' }
        city:       { type: string, description: 'City.', example: 'Berlin' }
```

<div class="width-100">

| Key | Type | Required | Description |
|-----|------|----------|-------------|
| `object.name` | string | Yes | CamelCase object name. Matched against `objectName:` join tag on every resource property that references this object. |
| `object.properties` | map | Yes | Field definitions. Each field uses the **same syntax as a resource property** — `type`, `description`, `validation`, `example`, and so on. |
| `object.extends` | string | No | CamelCase name of another canonical object whose resolved fields are inherited first. See [Composition](#composition-with-extends-and-omit). |
| `object.omit` | string[] | No | Names of inherited fields to drop from the `extends` base before this object's own properties are applied. |

</div>

### Composition with `extends` and `omit`

An object can inherit another canonical object's fields with `extends`, then trim and extend them.
This avoids re-declaring a shared shape when one variant is a near-copy of another — for example, a
read-only address snapshot derived from a writable address:

```yaml
# address-snapshot.object.yml
object:
    name: AddressSnapshot
    extends: Address                                # inherit all Address fields first
    omit: [id, idCompanyBusinessUnitAddress]        # drop the write-only identifiers
    properties:
        country: { type: string, description: 'Country name.', example: 'Germany' }   # add a read-only field
```

Fields resolve in this order, with later steps winning:

1. The fields inherited from `extends`.
2. Any field named in `omit` is removed.
3. This object's own `properties` are applied — a field redeclared here overrides the inherited one.

An `extends` cycle (for example, two objects that extend each other) is rejected at generation time
with an `ApiSchemaGenerationException`.

### The `objectName` join tag

A resource property opts into a canonical object by declaring `type: object` together with an
`objectName:` tag whose value equals the canonical `object.name`:

```yaml
# checkout.resource.yml
properties:
    billingAddress:
        type: object
        objectName: Address       # joins this property to the canonical Address object
        readable: false
        writable: true
        properties:
            zipCode: { type: string }
```

The `objectName` tag is dormant on its own: if no `address.object.yml` exists, the property's
inline `properties:` block is generated exactly as a normal [typed nested
object](#typed-nested-objects). When a canonical file for `Address` **is** present, the tag
activates and:

- The property's inline `properties:` are **replaced** by the canonical object's resolved shape.
- The mount attributes — `readable`, `writable`, `required`, `nullable` — stay on the referencing
  property. They describe how this property is mounted on this resource and are **not** owned by
  the canonical object, so the same canonical shape can be writable on one resource and read-only
  on another.
- A single shared `Generated\Api\{ApiType}\{Object}` class is emitted for the canonical object. No
  per-property companion class is generated for that property; every property tagged with the same
  `objectName` is typed to the one shared class.

{% info_block infoBox "Shared class versus per-resource class" %}

Without `objectName`, each `type: object` property generates its own per-resource value-object
class (for example, `CheckoutBillingAddressStorefrontObject`). With `objectName: Address`, all
matching properties across all resources instead share the single `Generated\Api\Storefront\Address`
class. Use a canonical object when several resources genuinely share one shape and you want them to
stay in lockstep; keep the inline form when each resource's shape is independent.

{% endinfo_block %}

### Validation

Field-level validation for a canonical object is authored in a parallel
`<dashed-name>.object.validation.yml` file, using the same format as a resource
[validation schema](/docs/integrations/spryker-api/api-platform/validation-schemas.html):

```yaml
# address.object.validation.yml
zipCode:
    - NotBlank: { message: 'ZIP code is required.' }
firstName:
    - NotBlank: { message: 'First name is required.' }
```

These constraints are lifted onto the generated canonical class. Every resource property that
references the object through `objectName` then carries an `Assert\Valid` cascade to that class, so
the canonical field rules are enforced wherever the object is used — you author the object's
validation once, in one place.

### Layer precedence

Canonical objects follow the same layer rules as resource schemas. The layer is detected from the
file path — a `/Pyz/` path is a project file, a `/SprykerFeature/` path is a feature file, and
anything else is core. Same-named objects merge by `object.name` with the precedence:

```text
project > feature > core
```

Because the merge is by `objectName`, a project can add a single field to a feature-layer canonical
object without redefining the whole object. Core ships no canonical object files today; the
mechanism is available to the project, feature, and core layers, and in practice projects are the
primary users.

## Documenting nested properties for OpenAPI and Swagger UI

Many endpoints accept or return structured JSON payloads — for example, a payment initialization
request that takes `payment`, `quote`, and `customer` sub-objects. Without explicit metadata,
those payloads appear as opaque `object` entries in the OpenAPI document, which means:

- The generated OpenAPI specification does not describe the child fields, their types, or which
  ones are required.
- The Swagger UI "Try Out" button shows an empty request body, forcing consumers to read code or
  external documentation to discover the expected shape.

The `map` property type combined with nested `openapiContext` entries closes both gaps.

### When to use this pattern

Use this pattern when the request or response body is a structured JSON object whose schema you
want to publish through OpenAPI, but you do not want to introduce a dedicated typed PHP class
for it. Typical cases are:

- Request payloads that aggregate fields from multiple transfer objects (for example, payment
  selection plus quote context).
- PSP- or provider-specific response payloads whose shape varies by configuration.

For payloads with a stable, strongly typed shape, prefer `type: object` so the generated PHP
class enforces the structure at the language level.

### Pattern

Combine `type: map` on the property with the following entries inside `openapiContext`:

<div class="width-100">

| Entry | Purpose |
|-------|---------|
| `properties` | Declares each child field with its own `type`, `description`, `format`, and `example`. Used by Swagger UI to render the field-by-field schema. |
| `required` | Lists the child fields that must be present on a request. Drives the "required" markers in Swagger UI and the OpenAPI specification. |
| `example` | A complete sample payload. This is the value Swagger UI prefills into the "Try Out" body, so consumers can execute the request immediately. |

</div>

When the property is a `map`, the generator merges `'type' => 'object'` into the emitted
`openapiContext`, so the property appears as an object — with the documented schema — in the
OpenAPI document while staying as a plain PHP `array` in the generated resource class.

### Worked example

The following extract is taken from
`src/Spryker/PaymentsRestApi/resources/api/storefront/payments.resource.yml`. It shows three
common shapes: a flat request object (`payment`), a request object with nested object children
(`quote`), and a response-only object whose contents vary at runtime (`preOrderPaymentData`).

```yaml
properties:
    payment:
        type: map
        writable: true
        readable: false
        required: true
        description: 'Payment selection for the pre-order initialization'
        openapiContext:
            required: ['paymentProviderName', 'paymentMethodName', 'amount']
            properties:
                paymentProviderName:
                    type: string
                    example: 'DummyPayment'
                paymentMethodName:
                    type: string
                    example: 'Invoice'
                amount:
                    type: integer
                    description: 'Amount in minor units (cents)'
                    example: 9999
            example:
                paymentProviderName: 'DummyPayment'
                paymentMethodName: 'Invoice'
                amount: 9999

    quote:
        type: map
        writable: true
        readable: false
        required: true
        description: 'Quote context required to initialize the payment'
        openapiContext:
            required: ['customer', 'billingAddress', 'currency']
            properties:
                customer:
                    type: object
                    required: ['firstName', 'lastName', 'email']
                    properties:
                        firstName: { type: string, example: 'Sonia' }
                        lastName: { type: string, example: 'Wagner' }
                        email: { type: string, format: email, example: 'sonia@acme.com' }
                billingAddress:
                    type: object
                    required: ['iso2Code']
                    properties:
                        iso2Code: { type: string, example: 'DE' }
                currency:
                    type: object
                    required: ['code']
                    properties:
                        code: { type: string, example: 'EUR' }
            example:
                customer:
                    firstName: 'Sonia'
                    lastName: 'Wagner'
                    email: 'sonia@acme.com'
                billingAddress:
                    iso2Code: 'DE'
                currency:
                    code: 'EUR'

    preOrderPaymentData:
        type: map
        writable: false
        readable: true
        required: false
        description: 'PSP-specific response payload returned by the payment provider'
        openapiContext:
            example:
                transactionId: 'tx_abc123'
                redirectUrl: 'https://psp.example.com/pay/tx_abc123'
```

### Read-only versus write-only payloads

- **Write-only request payloads** (`writable: true`, `readable: false`) should declare
  `properties`, `required`, and `example`. The first two drive request validation and the
  generated OpenAPI schema; `example` makes the Swagger UI "Try Out" body usable without
  edits.
- **Read-only response payloads** (`writable: false`, `readable: true`) only need
  `openapiContext.example` when the response shape is dynamic. If the response shape is fixed,
  prefer declaring `properties` (and optionally `required`) so consumers see the full schema.

### Validation note

`openapiContext.required` controls only the OpenAPI documentation. If a request field must be
enforced at runtime, add the matching constraint to the resource's validation schema — see
[Validation schemas](/docs/integrations/spryker-api/api-platform/validation-schemas.html).

## Automatic JSON:API request body examples

For JSON:API endpoints (`application/vnd.api+json`), the generator automatically wraps property-level examples in the JSON:API envelope (`data.type` + `data.attributes`) when it builds the OpenAPI request body. You define examples once per property; the generator assembles the envelope for every write operation.

Given:

```yaml
resource:
  name: Customers
  shortName: customers   # becomes the JSON:API "type" field

  properties:
    email:
      type: string
      writable: true
      openapiContext:
        example: "john@example.com"
    firstName:
      type: string
      writable: true
      openapiContext:
        example: "John"
    idCustomer:
      type: integer
      writable: false      # excluded from request body example
      openapiContext:
        example: 42
```

…the generated OpenAPI request body for `POST`, `PATCH`, and `PUT` operations is:

```json
{
  "data": {
    "type": "customers",
    "attributes": {
      "email": "john@example.com",
      "firstName": "John"
    }
  }
}
```

Rules the generator applies:

- The `shortName` value becomes the `type` field.
- Only **writable** properties are included — anything marked `writable: false` is filtered out (so identifiers and timestamps do not appear in the request example).
- Properties without an `openapiContext.example` are omitted from the example body.
- If no writable property has an example, no `requestBody` example is emitted at all — the operation appears without a prefilled "Try Out" body.

If you need a custom request body example that does not match this shape, override it at the operation level — see [Operations](#operations).

## Operations

Define which HTTP operations are available for the resource:

```yaml
operations:
  - type: Get                      # GET /customers/{id}
  - type: GetCollection            # GET /customers
  - type: Post                     # POST /customers
  - type: Put                      # PUT /customers/{id}
  - type: Patch                    # PATCH /customers/{id}
  - type: Delete                   # DELETE /customers/{id}
```

The operation names map to HTTP methods:
- `post` → POST (create)
- `get` → GET (single resource)
- `getCollection` → GET (collection)
- `put` → PUT (replace)
- `patch` → PATCH (update)
- `delete` → DELETE (remove)

### Operation options

Each operation entry accepts the following optional keys:

<div class="width-100">

| Key | Description |
|-----|-------------|
| `name` | Operation name used in the generated attribute. Required when a resource has several operations of the same type. |
| `uriTemplate` | Custom URL path for the operation. See [Custom URL paths](#custom-url-paths). |
| `description` | Prose shown for the operation in Swagger UI. |
| `openapiContext` | OpenAPI details for the operation: `summary`, `parameters`, `responses`, and a custom `requestBody` example. |
| `openapi` | Set to `false` to keep the route but hide the operation from the OpenAPI document and Swagger UI. |
| `security`, `securityMessage` | Operation-level security expression. See [Security expressions](#security-expressions). |
| `headers` | Response headers that API Platform adds to the successful response. See [Adding response headers](#adding-response-headers). |
| `requirements` | Regular expressions that the URI variables must match. See [Constraining URI variables](#constraining-uri-variables). |
| `controller` | Symfony controller that answers the operation instead of the provider. See [Replacing the controller of an operation](#replacing-the-controller-of-an-operation). |
| `extraProperties` | Additional operation metadata, for example `notFoundCode` and `notFoundMessage`. See [Documenting the not-found response](#documenting-the-not-found-response). |
| `openapiContext.responses` | The responses of the operation, with optional error `codes`. See [Declaring responses and error codes](#declaring-responses-and-error-codes). |

</div>

#### Documenting query parameters

Query parameters that a provider reads, such as `sort`, `filter[<resource>.<field>]`, or `q`, are not derived from the resource properties. Declare each of them under `openapiContext.parameters` so that it appears as an input field in Swagger UI. Use `schema.enum` for closed value sets, for example the supported sort fields.

```yaml
operations:
  - type: GetCollection
    description: 'List categories.'
    openapiContext:
      summary: 'Retrieve the category collection'
      parameters:
        - name: sort
          in: query
          required: false
          description: 'Sort field. Prefix with `-` for descending order.'
          schema:
            type: string
            enum: [categoryKey, -categoryKey, position, -position, name, -name]
          example: -position
        - name: parentCategoryKey
          in: query
          required: false
          description: 'Return only the direct children of this category.'
          schema:
            type: string
          example: computer
      responses:
        200:
          description: 'Category collection.'
```

Do not declare `page[limit]` and `page[offset]`: they are added to every paginated collection operation automatically. See [Pagination](#pagination).

Every entry of `openapiContext.parameters` needs a `name`. OpenAPI requires it, so an entry without a `name` makes `api:generate` fail instead of being dropped silently.

#### Hiding an operation from the documentation

Some operations exist only to answer legacy URL shapes with a `400` or `501` error, for example `GET /abstract-products/abstract-product-prices` next to the real `GET /abstract-products/{sku}/abstract-product-prices`. Mark them with `openapi: false`. The route keeps working, but Swagger UI does not list the operation as an endpoint.

```yaml
operations:
  - type: GetCollection
    name: getAbstractProductPricesBare
    uriTemplate: /abstract-products/abstract-product-prices
    description: 'Returns 400 when called without the abstract product SKU.'
    openapi: false
```

#### Adding response headers

Use `headers` to add fixed headers to the successful response of an operation. The headers apply to every HTTP method, so you can use them on a `Post`. This is different from `cacheHeaders`, which applies only to `GET` and `HEAD`. Each header name maps to a string value. A value that is not a string makes `api:generate` fail.

For example, an access token response must not be cached:

```yaml
operations:
  - type: Post
    headers:
      Cache-Control: no-store
      Pragma: no-cache
```

#### Constraining URI variables

By default, a URI variable matches one path segment, so it cannot contain a slash. Use `requirements` to give a variable its own regular expression. For example, a glossary key can contain slashes:

```yaml
operations:
  - type: Get
    uriTemplate: '/glossary-keys/{key}'
    uriVariables:
      key: { identifiers: [key] }
    requirements:
      key: '.+'
```

#### Replacing the controller of an operation

Use `controller` to name a Symfony controller that answers the operation. Resources that need an operation only to build the IRI of their sub-resources use it together with `openapi: false`, so the route stays unreachable and hidden:

```yaml
operations:
  - type: Get
    uriTemplate: '/wishlists/{wishlistUuid}/wishlist-items/{uuid}'
    controller: ApiPlatform\Symfony\Action\NotFoundAction
    internal: true
    read: false
    output: false
    openapi: false
```

`internal: true` states that the operation is unreachable on purpose, so the contract coverage check does not count it as a gap. `output: false` states that the operation returns no body.

#### Declaring responses and error codes

The responses under `openapiContext.responses` are the single source of truth for the contract of an operation. The generator carries them into the OpenAPI document and into the [contract coverage](/docs/integrations/spryker-api/api-platform/contract-coverage.html) check. An operation that you hide with `openapi: false` keeps its declared statuses for the check.

An error response can list the error codes that it answers with. Use `codes` on a `4xx` or `5xx` response. Each entry is either a code string or an object with a `code` and a `description`. A response that declares `codes` needs a `description`. Always quote a code, because a JSON:API error code is a string and `'005'` keeps its leading zero:

```yaml
operations:
  - type: Delete
    openapiContext:
      responses:
        422:
          description: 'The voucher code cannot be removed from the cart.'
          codes:
            - code: '3301'
              description: 'The voucher code is not applied to the cart.'
            - '3303'
```

Each code becomes one JSON:API error example in the OpenAPI document.

Declare codes that every operation of a resource shares once with `commonErrorCodes` at the resource level. Each entry needs a `status` and a `code`. A common code is added to every response with the same status that declares `codes`. It never creates a response, so `api:generate` fails when no operation of the merged resource declares `codes` for that status:

```yaml
resource:
  name: Carts
  shortName: carts

  commonErrorCodes:
    - status: 422
      code: '901'
      description: 'Request validation failed.'
```

`api:generate` reports all invalid declarations at once, for example `codes` on a success status or a `commonErrorCodes` entry without an error status.

The Storefront API also documents its shared error codes on every response that declares `codes`. See [Error responses](/docs/integrations/spryker-api/authenticating-and-authorization/security.html#error-responses).

#### Documenting the not-found response

On the Storefront API, the OpenAPI document and the real `404` response must show the same error. There are two ways to declare it.

On the Backend API, both declarations have no effect on the OpenAPI document. It always shows the code `007` and the message `Not found`. The provider constants still change the `404` response at runtime.

**In the resource schema.** Use this when the module raises its own not-found error. Set `notFoundCode` and `notFoundMessage` in the `extraProperties` of the operation. This declaration only documents the error, and the document shows the message as written. Use the name of the URI variable in the message, for example `Customer with reference "{customerReference}" was not found.`:

```yaml
operations:
  - type: Get
    uriTemplate: '/customers/{customerReference}/addresses/{uuid}'
    extraProperties:
      notFoundCode: '404'
      notFoundMessage: 'Address was not found.'
```

**In the provider.** Add two constants with `NOT_FOUND` in the name. Their names must be the same except that one contains `MESSAGE` and the other contains `CODE`:

```php
public const string ERROR_CODE_CUSTOMER_NOT_FOUND = '404';

public const string ERROR_MESSAGE_CUSTOMER_NOT_FOUND = 'Customer not found.';
```

The runtime returns this error when the provider returns `null` for a missing item, and the OpenAPI document of the Storefront API uses the same pair. A provider can declare only one pair, because a `null` result does not say which entity is missing. A second pair throws an `AmbiguousNotFoundErrorDeclarationException`. The declaration in `extraProperties` takes precedence over the provider constants.

#### Error responses in the OpenAPI document

You do not have to declare the common error responses. The generated OpenAPI document adds them to every operation:

- `400` to every operation.
- `401` and `403` to every protected operation. An operation is protected when it has a `security` expression or when `securityBearerAuthRequired` is set on it. Use `securityBearerAuthRequired` for an operation whose processor demands a bearer token without a `security` expression.
- `404` to every item operation.
- A `default` response to every operation. It covers `405`, `406`, and `500`. For operations with a request body, it also covers `415`.

All error responses except `500` use the Glue error schema with examples. A `500` response uses the error resource of API Platform, which also has the members `id`, `title`, and `type`. Responses that you declare are kept, and the error examples that you declare for them are kept too.

### Write-only resources need `gen_id: false`

Serializing a created representation normally includes an IRI pointing at the new resource, which the serializer builds from the resource's item operation. A resource that declares only a `Post` and no `Get` has no item operation, so there is no IRI to build and the success response fails to serialize.

Turn the ID generation off for that operation:

```yaml
operations:
  - type: Post
    description: 'Initialize a pre-order payment'
    normalizationContext:
        gen_id: false
```

This applies to action-shaped resources—payments, cancellations, and similar endpoints that accept a command and return a result rather than exposing a retrievable entity.

## Pagination

API Platform provides built-in pagination for collection endpoints (`GetCollection`). You can configure pagination behavior per resource using YAML schema options.

### Pagination options

<div class="width-100">

| Option | Type | Description |
|--------|------|-------------|
| `paginationEnabled` | `boolean` | Enables or disables pagination for this resource. When `false`, `GetCollection` returns all results without pagination. Default: inherits from global configuration. |
| `paginationItemsPerPage` | `integer` | Number of items returned per page. Overrides the global default. |
| `paginationMaximumItemsPerPage` | `integer` | Maximum number of items a client can request per page via the `page[limit]` query parameter. Larger values are clamped to this maximum. |
| `paginationClientEnabled` | `boolean` | Allows clients to enable or disable pagination via the `pagination` query parameter (for example, `?pagination=false`). |
| `paginationClientItemsPerPage` | `boolean` | Allows clients to set the number of items per page via the `page[limit]` query parameter. |

</div>

Spryker resources use the JSON:API offset pagination parameters `page[limit]` and `page[offset]`. The OpenAPI document exposes these two parameters on every paginated collection operation instead of API Platform's native `page` and `itemsPerPage`.

The global default for `paginationItemsPerPage` is defined in the project's `api_platform.php` configuration file. To override it for a specific resource, set `paginationItemsPerPage` in the resource schema.

### Minimal pagination example

```yaml
resource:
  name: Products
  shortName: products

  paginationEnabled: true
  paginationItemsPerPage: 10

  operations:
    - type: GetCollection
```

### Full pagination example

```yaml
resource:
  name: Products
  shortName: products

  paginationEnabled: true
  paginationItemsPerPage: 20
  paginationMaximumItemsPerPage: 100
  paginationClientEnabled: true
  paginationClientItemsPerPage: true

  operations:
    - type: GetCollection
    - type: Get
```

With this configuration, clients can use the following query parameters:

```bash
# Default pagination (20 items per page)
GET /products

# Third page of 20 items
GET /products?page[offset]=40

# Request 50 items per page (up to maximum of 100)
GET /products?page[limit]=50

# 50 items per page, second page
GET /products?page[limit]=50&page[offset]=50
```

A `page[limit]` below `1` falls back to the default items per page, and a negative `page[offset]` is treated as `0`. A page number parameter such as `page=3` is not supported.

### Generated output

The pagination options are rendered as named parameters in the `#[ApiResource]` attribute:

```php
#[ApiResource(
    operations: [new GetCollection(), new Get()],
    shortName: 'products',
    provider: ProductsBackendProvider::class,
    paginationItemsPerPage: 20,
    paginationEnabled: true,
    paginationMaximumItemsPerPage: 100,
    paginationClientEnabled: true,
    paginationClientItemsPerPage: true
)]
```

### Provider requirements

Providers extending `Spryker\ApiPlatform\State\Provider\AbstractProvider` call `buildPaginationTransfer()` to read `page[limit]` and `page[offset]` from the request into a `PaginationTransfer`, pass it to the facade, and call `setCollectionPagination()` with the total number of results:

```php
$paginationTransfer = $this->buildPaginationTransfer();
$criteriaTransfer->setPagination($paginationTransfer);

$collectionTransfer = $this->facade->getCollection($criteriaTransfer);

$nbResults = $collectionTransfer->getPagination()?->getNbResults();
if ($nbResults !== null) {
    $this->setCollectionPagination($paginationTransfer->getOffsetOrFail(), $paginationTransfer->getLimitOrFail(), $nbResults);
}

return $resources;
```

`buildPaginationTransfer()` resolves `page[limit]` against `paginationItemsPerPage` and `paginationMaximumItemsPerPage` and `page[offset]` against `0`. `setCollectionPagination()` renders the top-level `meta.pagination` object with `numFound`, `currentPage`, `maxPage`, and `currentItemsPerPage`, and the `first`, `last`, `prev`, and `next` entries of the top-level `links` object. Collection members do not carry pagination data.

```json
{
    "links": {
        "first": "https://glue-backend.mysprykershop.com/products?page[limit]=20&page[offset]=0",
        "last": "https://glue-backend.mysprykershop.com/products?page[limit]=20&page[offset]=80",
        "prev": "https://glue-backend.mysprykershop.com/products?page[limit]=20&page[offset]=20",
        "next": "https://glue-backend.mysprykershop.com/products?page[limit]=20&page[offset]=60"
    },
    "meta": {
        "pagination": {
            "numFound": 97,
            "currentPage": 3,
            "maxPage": 5,
            "currentItemsPerPage": 20
        }
    },
    "data": []
}
```

Native API Platform resources that do not extend `AbstractProvider` return a `TraversablePaginator` instead. See [Native API Platform resources](/docs/integrations/spryker-api/api-platform/native-api-platform-resources.html).

### Adding meta data to a collection

A provider that extends `AbstractProvider` can describe the collection as a whole, for example the approval status of a cart. Call `addCollectionMeta()` with the name of the member and its value:

```php
$this->addCollectionMeta('approvalStatus', 'waiting');
```

API Platform adds each member to the top-level `meta` object of the JSON:API collection response, next to `pagination`. Single-resource responses do not get these members.

```json
{
    "meta": {
        "approvalStatus": "waiting"
    },
    "data": []
}
```

### Global pagination defaults

Global pagination defaults can be configured in the application configuration file. Per-resource settings override the global defaults. See [API Platform configuration](/docs/integrations/spryker-api/api-platform/configuration.html) for details.

## Relationships

Define relationships between resources to enable including related resources via the `?include=` query parameter.

### includes section

Declares what relationships this resource can include. `includes` is declared once on the parent resource — the child resource does not need a reverse declaration.

```yaml
includes:
  - relationshipName: addresses
    targetResource: CustomersAddresses
    uriVariableMappings:
      customerReference: customerReference
```

**Entry fields:**

<div class="width-100">

| Field | Required | Description |
|-------|----------|-------------|
| `relationshipName` | Yes | Name used in the `?include=` parameter and as the JSON:API relationship key. |
| `targetResource` | Yes | The `name` of the included resource as declared in its `resource.yml` (for example, `CustomersAddresses`). Also determines the JSON:API `type` field of the related resources. |
| `uriVariableMappings` | Conditional | Maps properties from the parent resource to the URI variables of the included resource. Required when the included resource is routed by URI variables. Format: `parentProperty: childUriVariable`. Ignored when `resolverClass` is set. |
| `uriTemplate` | Optional | Explicit URI template for the included resource when it has multiple operations and the relationship must target a specific path (for example, `/abstract-products/{abstractProductSku}/abstract-product-prices`). |
| `resolverClass` | Optional | Fully qualified class name of a relationship resolver. Use when the relationship cannot be expressed via URI variables — the resolver receives the parent resources and the request context, and returns the related resources directly. When `resolverClass` is set, `uriVariableMappings` and `uriTemplate` are not used for routing. See [Custom relationship resolvers](/docs/integrations/spryker-api/api-platform/relationships.html#custom-relationship-resolvers). |
| `autoInclude` | Optional | Resolve this relationship for every response of the parent type, even when the client did not request it via `?include=`. Use `autoIncludeMaxDepth` and `autoIncludeMinDepth` to bound where in the response graph the auto-include applies. |

</div>

#### URI-variable mapping example

For relationships routed by sub-resource URLs, map parent properties to child URI variables:

```yaml
includes:
  - relationshipName: abstract-product-prices
    targetResource: AbstractProductPrices
    uriTemplate: /abstract-products/{abstractProductSku}/abstract-product-prices
    uriVariableMappings:
      sku: abstractProductSku
```

#### Resolver-based example

For relationships whose targets cannot be derived from URI variables (for example, derived from order state or aggregated across multiple sources), reference a resolver class:

```yaml
includes:
  - relationshipName: order-shipments
    targetResource: OrderShipments
    resolverClass: Spryker\Glue\ShipmentsRestApi\Api\Storefront\Relationship\OrderShipmentsRelationshipResolver
```

**Further reading:** [Resource relationships](/docs/integrations/spryker-api/api-platform/relationships.html) — full reference for declaring, resolving, and troubleshooting relationships between API Platform resources, including provider-based and resolver-based dispatch, response shape, validation, and worked examples.

## Sort priority for included resources

The JSON:API response wraps related resources in an `included` array. By default, API Platform sorts that array alphabetically by resource `type`. Use `includedSortPriority` on a resource to override where its entries appear relative to other types.

### How it works

<div class="width-100">

| Rule | Behavior |
|------|----------|
| Default | Every resource has an implicit priority of `0`. |
| Higher priority | Entries appear **later** in the `included` array. |
| Equal priority | Entries are sorted alphabetically by `type`. |

</div>

The priority is read from the resource's own `.resource.yml` and applied globally to every response that surfaces that type in `included`.

### Syntax

```yaml
resource:
  name: CartItems
  shortName: items

  includedSortPriority: 100
```

The generator passes the value through to the generated `#[ApiResource]` attribute via `extraProperties`:

```php
#[ApiResource(
    shortName: 'items',
    extraProperties: ['includedSortPriority' => 100],
    // ...
)]
```

### When to set a custom priority

Set `includedSortPriority` higher than `0` when a resource must appear after its nested children in the `included` array. The typical case is cart-item-like resources whose `?include=` chain resolves to abstract or concrete products: keeping the parent items last preserves the ordering of the legacy REST API and matches the order most clients expect when iterating the `included` array.

The following resources ship with `includedSortPriority: 100`:

- `items`
- `guest-cart-items`
- `bundle-items`
- `configurable-bundle-template-image-sets`

All other shipped resources rely on the default of `0`. Override the priority on project-level resources only when you need to enforce a specific ordering in `included`.

{% info_block infoBox "Sort priority is not a guarantee of stable ordering across versions" %}

`includedSortPriority` is a hint for the sort algorithm, not a JSON:API contract. Clients should still address resources by `type` and `id` rather than by index in the `included` array.

{% endinfo_block %}

## Resource generation process

### Generation workflow

The resource generation process is organized into distinct phases, each producing result objects for comprehensive error tracking and reporting:

```MARKDOWN
1. Preparation Phase
   ↓
2. Schema Parsing Phase → ParseResult
   - Load validation schemas
   - Parse validation rules
   - Load resource schemas
   - Parse resource definitions
   ↓
3. Schema Merging Phase → MergeResult
   - Merge schemas (Core → Feature → Project)
   - Track contributing source files
   ↓
4. Validation Phase → ValidationResult
   - Validate merged schemas
   - Apply validation rules
   ↓
5. Code Generation Phase
   - Generate PHP resource classes
   - Write files to output directory
   ↓
6. Cache Update
```

### Result objects

Each phase produces result objects that encapsulate both successful outcomes and failures:

- **ParseResult**: Contains grouped schemas and tracks failed validation files and schema files that could not be parsed
- **MergeResult**: Contains successfully merged schemas and tracks resources that failed to merge
- **ValidationResult**: Contains validated schemas and tracks resources that failed validation with detailed error messages

This structured approach ensures that errors in one resource do not block the generation of other valid resources, and provides clear feedback about what succeeded and what failed.

### Extending an existing resource (schema layering)

Spryker automatically merges schemas from multiple layers:

**Core layer** (lowest priority):

**vendor/spryker/customer/resources/api/backend/customer.resource.yml**

```yaml
resource:
  name: Customers
  properties:
    email:
      type: string
    firstName:
      type: string
```

**Feature layer** (medium priority):

**src/SprykerFeature/CRM/resources/api/backend/customer.resource.yml**

```yaml
resource:
  name: Customers
  properties:
    phone:
      type: string      # Added property
```

**Project layer** (highest priority):

**src/Pyz/Glue/Customer/resources/api/backend/customer.resource.yml**

```yaml
resource:
  name: Customers
  properties:
    email:
      required: true    # Override core definition
    customField:
      type: string      # Project-specific field
```

**Merged result:**

```yaml
resource:
  name: Customers
  properties:
    email:
      type: string
      required: true    # From project layer
    firstName:
      type: string      # From core layer
    phone:
      type: string      # From feature layer
    customField:
      type: string      # From project layer
```

### Generated resource class

The generator creates a complete PHP class with API Platform attributes:

```php
<?php

declare(strict_types=1);
namespace Generated\Api\Backend;

use ApiPlatform\Metadata\ApiResource;
use ApiPlatform\Metadata\ApiProperty;
use Symfony\Component\Validator\Constraints as Assert;
use ApiPlatform\Metadata\Get;
use ApiPlatform\Metadata\GetCollection;
use ApiPlatform\Metadata\Post;
use ApiPlatform\Metadata\Patch;
use ApiPlatform\Metadata\Delete;

#[ApiResource(
    operations: [new Post(), new Get(), new GetCollection(), new Patch(), new Delete()],
    shortName: 'customers',
    provider: CustomerBackendProvider::class,
    processor: CustomerBackendProcessor::class,
    paginationItemsPerPage: 10,
    paginationEnabled: true,
    paginationMaximumItemsPerPage: 100,
    paginationClientEnabled: true,
    paginationClientItemsPerPage: true
)]
final class CustomersBackendResource
{
    #[ApiProperty(writable: false)]
    public ?int $idCustomer = null;

    #[ApiProperty(openapiContext: ['example' => 'john@example.com'])]
    #[Assert\NotBlank(groups: ['customers:create'])]
    #[Assert\Email(groups: ['customers:create'])]
    public ?string $email = null;

    #[ApiProperty(identifier: true, writable: false)]
    public ?string $customerReference = null;

    public ?bool $isActive = true;

    // Getters, setters, toArray(), fromArray() methods...
}
```

## Debugging schemas

### Debug commands

```bash
# List all resources
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:debug --list

# Show specific resource
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:debug customers --api-type=backend

# Show merged schema
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:debug customers --api-type=backend --show-merged

# Show contributing source files
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:debug customers --api-type=backend --show-sources

# Validate schemas without generating
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate --validate-only
```

To list the list-shaped properties and how well the published contract describes their elements, use `api:collections:report`. See [Report untyped collections](/docs/integrations/spryker-api/api-platform/typed-collections.html#report-untyped-collections).

### Common schema errors

The generator validates schemas and provides detailed error messages:

```bash
# Missing required fields
Error: Resource "customers" is missing required field "name"

# Invalid operation type
Error: Invalid operation type "INVALID". Must be one of: Get, Post, Put, Patch, Delete, GetCollection

# Invalid property type
Error: Property "age" has invalid type "int". Must be one of: string, integer, number, boolean, array, object

# Provider class not found
Error: Provider class "Pyz\Glue\Customer\Api\Backend\Provider\MissingProvider" does not exist
```

## Advanced schema features

### Custom URL paths

Operations support `uriTemplate` and `uriVariables` to define custom URL paths, including sub-resource URLs like `/customers/{customerReference}/addresses`.

#### Sub-resource with full CRUD

Define a child resource with nested URLs by adding `uriTemplate` and `uriVariables` to each operation:

**customers-addresses.resource.yml**

```yaml
resource:
  name: CustomersAddresses
  shortName: customers-addresses

  operations:
    - type: GetCollection
      uriTemplate: '/customers/{customerReference}/addresses'
      uriVariables:
        customerReference:
          toProperty: 'customer'
          fromClass: CustomersStorefrontResource

    - type: Get
      uriTemplate: '/customers/{customerReference}/addresses/{uuid}'
      uriVariables:
        customerReference:
          toProperty: 'customer'
          fromClass: CustomersStorefrontResource
        uuid:
          fromClass: CustomersAddressesStorefrontResource

    - type: Post
      uriTemplate: '/customers/{customerReference}/addresses'
      uriVariables:
        customerReference:
          toProperty: 'customer'
          fromClass: CustomersStorefrontResource
```

**`uriVariables` properties:**
- `fromClass`: The generated resource class the variable originates from
- `toProperty`: The property on the current resource that links to the parent resource

#### Action-style sub-resource

For single-action endpoints nested under a parent resource:

**customers-confirm-registration.resource.yml**

```yaml
resource:
  name: CustomersConfirmRegistration
  shortName: customers-confirm-registration

  operations:
    - type: Post
      uriTemplate: /customers/{customerReference}/confirm-registration
```

For more details on `uriTemplate`, `uriVariables`, and sub-resource patterns, see the [API Platform sub-resources documentation](https://api-platform.com/docs/core/subresources/).

### Security expressions

Security expressions protect resources and operations using [Symfony's ExpressionLanguage](https://symfony.com/doc/current/security/expressions.html). They require the SecurityBundle to be configured. See [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html) for setup instructions.

{% info_block infoBox "Where roles come from" %}

Roles like `ROLE_CUSTOMER` in security expressions come from OAuth scopes that are automatically mapped to Symfony roles. The mapping convention is as follows: a scope name is uppercased, hyphens become underscores, and the result is prefixed with `ROLE_`. For example, the `customer` scope becomes `ROLE_CUSTOMER`, and the `back-office-user` scope becomes `ROLE_BACK_OFFICE_USER`.

Scopes are provided by scope provider plugins registered in `OauthDependencyProvider::getScopeProviderPlugins()`. The following table lists the out-of-the-box scope provider plugins and the scopes they provide:

<div class="width-100">

| Plugin | Scopes |
|--------|--------|
| `CustomerOauthScopeProviderPlugin` | `customer` |
| `CompanyUserOauthScopeProviderPlugin` | `company_user` |
| `AgentOauthScopeProviderPlugin` | `agent` |
| `CustomerImpersonationOauthScopeProviderPlugin` | `customer_impersonation`, `customer` |
| `UserOauthScopeProviderPlugin` | `user`, plus `back-office-user` when no user type plugin claims the user |
| `MerchantUserTypeOauthScopeProviderPlugin` | `merchant-user`, for users assigned to a merchant |
| `WarehouseOauthScopeProviderPlugin` | `warehouse` |

</div>

For details on how the mapping works, see [Security — Roles and OAuth scope mapping](/docs/integrations/spryker-api/authenticating-and-authorization/security.html). For instructions on setting up scopes, see [Integrate the authorization scopes](/docs/integrations/spryker-api/backend-api/integrate-backend-api/integrate-the-authorization-scopes.html).

{% endinfo_block %}

Three types of security expressions are supported:

<div class="width-100">

| Expression | Evaluated | Use case | When to use |
|-----------|-----------|----------|-------------|
| `security` | Before the request is processed | Check user roles or authentication status | For role or authentication checks that do not depend on the request body. |
| `securityPostDenormalize` | After the request body is deserialized | Check authorization based on submitted data | When authorization depends on the deserialized resource `object`, for example, to verify the user owns the resource being modified. |
| `securityPostValidation` | After validation passes | Check authorization based on validated data | When authorization depends on validated data, for example, to verify a value is within the user's authorized limit after validation confirms the data is structurally correct. |

</div>

#### Resource-level security

Applies to all operations on the resource:

```yaml
resource:
  name: Customers
  shortName: customers
  security: "is_granted('ROLE_USER')"
```

#### Operation-level security

Applies to a specific operation, overriding resource-level security:

```yaml
resource:
  name: Customers
  shortName: customers

  operations:
    - type: Post
      # No security — public registration

    - type: Get
      security: "is_granted('ROLE_USER')"

    - type: Patch
      security: "is_granted('ROLE_USER')"
```

#### Post-denormalize security

Evaluated after the request body has been deserialized. The `object` variable contains the resource instance:

```yaml
resource:
  name: Orders
  shortName: orders
  security: "is_granted('ROLE_USER')"
  securityPostDenormalize: "is_granted('EDIT', object)"
```

{% info_block infoBox "Custom voter attributes" %}

`EDIT` in the example is a **custom voter attribute** — it is an application-defined string, not a built-in Symfony or Spryker constant. For `is_granted('EDIT', object)` to work, you must register a custom Symfony [Voter](https://symfony.com/doc/current/security/voters.html) that supports the `EDIT` attribute and implements the authorization logic, for example, checking that the authenticated user owns the resource.

Use `securityPostDenormalize` when the authorization decision depends on the **submitted request data** (the deserialized `object`), such as verifying resource ownership.

{% endinfo_block %}

#### Post-validation security

Evaluated after validation has passed:

```yaml
resource:
  name: Payments
  shortName: payments
  securityPostValidation: "is_granted('PROCESS', object)"
```

{% info_block infoBox "Custom voter attributes" %}

`PROCESS` in the example is a **custom voter attribute** — it is an application-defined string, not a built-in Symfony or Spryker constant. For `is_granted('PROCESS', object)` to work, you must register a custom Symfony [Voter](https://symfony.com/doc/current/security/voters.html) that supports the `PROCESS` attribute.

Use `securityPostValidation` when the authorization decision depends on **validated data**, for example, to verify a payment amount is within the user's authorized limit after validation confirms the data is structurally correct.

{% endinfo_block %}

For detailed information about the authentication flow, role mapping, and accessing the authenticated user in providers, see [Security](/docs/integrations/spryker-api/authenticating-and-authorization/security.html).

### MCP tools

A resource schema can also declare an `mcp:` section. The generator writes it as MCP tool operations, validates it, and rejects duplicate tool names. For the syntax and how to add a tool, see [Add tools to the Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/add-tools-to-storefront-mcp-server.html).

## Generation commands

### Basic generation

```bash
# Generate all configured API types
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate

# Generate specific API type
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate backend
docker/sdk cli GLUE_APPLICATION=GLUE_STOREFRONT glue api:generate storefront

# Generate with options
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate --dry-run           # Preview without writing
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate --validate-only     # Only validate schemas
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate --resource=customers  # Generate single resource
docker/sdk cli GLUE_APPLICATION=GLUE_BACKEND glue api:generate --keep-existing       # Keep generated files the schemas no longer produce
```

### What the generator writes and removes

The generator keeps the output directory in place and changes it as little as possible:

- It writes a generated file only when the content changes. The `@generated` header of a file has no time stamp, so unchanged schemas produce identical files. Because of this, the container of a Glue application in debug mode is not rebuilt on every request.
- After a complete run, it removes only the generated files that the current schemas no longer produce. Use `--keep-existing` to keep them.
- `--validate-only` does not remove generated files. It stops at the first valid resource and does not report invalid schemas that it found before. To check all schemas, run `api:generate` without the option.
- The container becomes stale when you add, change, or remove a schema file or a schema directory.

{% info_block warningBox "Overriding the generator" %}

`ResourceGenerator::prepareGeneration()` no longer has the `$isKeepExisting` parameter and no longer removes the output directory. If your project overrides `prepareGeneration()` or `cleanOutputDirectory()`, adapt the override.

{% endinfo_block %}

### Output

```bash
Generating API resources for ApiType: backend

Discovering schema files...
Validating schemas... OK
Merging schemas... OK

Generating resources:
 10/10 [============================] 100%

Generated: 10 file(s)
Cache updated

Done!
```

## Schema validation rules

The generator enforces these rules:

### Required fields

Every resource must have:
- `name` - Internal resource name
- `shortName` - URL-friendly name
- At least one `operation`
- At least one `property`

### Valid operation types

Only these operation types are allowed:
- `Get` - Retrieve single resource
- `GetCollection` - Retrieve collection
- `Post` - Create resource
- `Put` - Replace entire resource
- `Patch` - Update partial resource
- `Delete` - Delete resource

### Valid property types

Only these property types are allowed:
- `string`
- `integer`
- `number`
- `boolean`
- `array`
- `object`
- `map`
- `mixed`

### Provider/Processor validation

- Provider/Processor classes must exist
- Classes must implement correct interfaces
- Namespaces must be valid PHP namespaces

## Best practices

### 1. Use semantic naming

```yaml
# ✅ Good
resource:
  name: Customers              # PascalCase plural — used for schema merging
  shortName: customers         # lowercase kebab-case plural — JSON:API type + URL segment

# ✅ Good — multi-word
resource:
  name: AbstractProductPrices
  shortName: abstract-product-prices

# ❌ Bad — wrong shortName casing/form
resource:
  name: Customers
  shortName: Customer          # Should be lowercase plural

# ❌ Bad — abbreviated, unclear
resource:
  name: CustomerData
  shortName: cust
```

### 2. Document all properties

```yaml
# ✅ Good
email:
  type: string
  description: "The customer's email address used for login and notifications"

# ❌ Bad
email:
  type: string
```

### 3. Leverage schema merging

Core — define base properties:

**src/Spryker/Customer/resources/api/backend/customer.resource.yml**

```yaml
resource:
  name: Customers
  properties:
    email:
      type: string
```

Project — only override what is needed:

**src/Pyz/Glue/Customer/resources/api/backend/customer.resource.yml**

```yaml
resource:
  name: Customers
  properties:
    email:
      required: true  # ← Only the difference
```

### 4. Use readable/writable correctly

```yaml
# Read-only fields (IDs, timestamps)
idCustomer:
  type: integer
  writable: false

# Write-only fields (passwords)
password:
  type: string
  readable: false

# Read-write fields (normal data)
email:
  type: string
  writable: true
  readable: true
```
