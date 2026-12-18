---
title: Release notes 202612.0
description: Release notes for Spryker Cloud Commerce OS version 202612.0
last_updated: December 22, 2026
template: concept-topic-template
---

Spryker Cloud Commerce OS is an end-to-end solution for digital commerce. This document contains a business-level description of new features and improvements.

For information about installing Spryker, see [Getting started guide](/docs/dg/dev/development-getting-started-guide). 

## B2B Business-Ready Commerce Experiences

### Customer item numbers: buyers search and order with their own item numbers {% include badge.html type="feature" %}

B2B buyers can now use their own item numbers to find and order products, while sellers maintain the mapping to their catalog products. Customer item numbers are managed at company level and can be used across search, quick order, and key order-related touchpoints. This reduces the need to translate buyer-specific product identifiers into seller SKUs.

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/customer-item-numbers.mp4||"
%}

**Key capabilities:**
- Map a company-specific customer item number to an existing concrete product
- Let buyers search and quick-order with customer item numbers and display them across configurable storefront and order touchpoints
- Allow authorized users to manage mappings in the Back Office, via CLI import, and on the PDP with company-role permissions

**Business benefits:**
- Reduces lookup effort for buyers who work with their own product numbers
- Supports faster self-service ordering with less reliance on sales teams
- Helps sellers maintain company-specific product mappings without exposing data across companies

**Documentation:**
- [Customer Item Numbers feature overview](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview)
- [Install the Customer Item Numbers feature](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature)
- [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers)

### Shopping Assistant: conversational product discovery and support {% include badge.html type="early-access,feature" %}

The Shopping Assistant adds a conversational buying experience to the storefront for logged-in buyers. Buyers can describe what they need in natural language, ask follow-up questions, and receive product suggestions, product information, and answers grounded in shop data and product documents. The assistant also respects access rules, so it only uses products, documents, and assets that the buyer is allowed to see.

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/shopping-assistant-no-bg-music.mp4||"
%}

**Key capabilities:**
- Support conversational product discovery with follow-up questions, streaming responses, and conversation history
- Answer product and policy questions from live shop data, CMS pages, and approved product documents with source links
- Help company users find compatible spare parts and services for their assets, with Back Office controls for enablement, prompts, and AI model selection

**Business benefits:**
- Helps buyers find relevant products faster without knowing exact catalog terms
- Supports self-service in technical and high-consideration purchase journeys
- Gives merchants Back Office control over enablement, prompts, and AI models

**Documentation:**
- [Storefront Assistant feature overview](/docs/pbc/all/ai-commerce/latest/storefront-assistant)
- [Storefront Assistant developer overview](/docs/dg/dev/ai/ai-commerce/storefront-assistant/storefront-assistant)
- [Storefront Assistant agents](/docs/dg/dev/ai/ai-commerce/storefront-assistant/storefront-assistant-agents)
- [How document semantic search works](/docs/dg/dev/ai/ai-commerce/storefront-assistant/document-semantic-search/storefront-assistant-document-semantic-search#how-document-semantic-search-works)

### Visual add to cart: PDF support {% include badge.html type="early-access,feature" %}

Visual add to cart now supports PDF uploads in addition to images. On the Quick Order page, buyers can upload order forms or requisition lists, including multi-page PDFs. The recognized items can then be added to the cart, turned directly into an order, or sent as a request for quote.

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/visual-add-to-cart.mp4||"
%}

**Key capabilities:**
- Upload PDF documents to Visual add to cart on the Quick Order page
- Support for text-based and scanned PDFs
- Read items across multiple pages and add them to the cart, turn them directly into an order, or request a quote (RFQ)

**Business benefits:**
- Reduces manual re-entry for document-based B2B orders
- Better matches how buyers typically receive order documents
- Brings the feature closer to customer expectations from demos and real use cases

**Documentation:**
- [Visual Add to Cart feature overview](/docs/pbc/all/ai-commerce/latest/visual-add-to-cart)
- [Visual Add to Cart developer overview](/docs/dg/dev/ai/ai-commerce/visual-add-to-cart/visual-add-to-cart)
- [Install Visual Add to Cart](/docs/dg/dev/ai/ai-commerce/visual-add-to-cart/install-visual-add-to-cart)

### Custom configurable products {% include badge.html type="improvement" %}

Merchants can now model complex configurable products natively and let buyers configure them directly in the storefront. Configurations are defined through an importable file with dependency logic, while the storefront automatically disables incompatible options. 

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/Custom%20Configurable%20Products.png|Custom configurable products|"
%}

**Key capabilities:**
- Set up product configurations in the Back Office: in the Configurator Setup tab of a product variant, download a template or the current configuration, edit it, and upload it.
- Validate configurations before they are saved: the Back Office lists each error with its location in the file, and the product configuration import rejects invalid rows.
- Connect any product configurator, your own or an external one, through new extension points for recognizing, validating, templating, and summarizing its configurations.

**Business benefits:**
- Enables self-service purchase of complex B2B products that are not practical to model as variants
- Reduces manual sales involvement for configured and repeat orders
- Gives merchants flexibility to use native configuration, external configurators, or both

**Documentation:**
- [Creating configurable products](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/configurable-product-feature-overview/configurable-product-feature-overview.html#creating-configurable-products) 
- [Install the Product Configuration feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-configuration-feature.html#5-set-up-the-configurable-product-configurator) 
- [Edit product variants](/docs/pbc/all/product-information-management/latest/base-shop/manage-in-the-back-office/products/manage-product-variants/edit-product-variants.html#configurator-setup-tab) 
- [Create a product configurator (how-to)](/docs/pbc/all/product-information-management/latest/base-shop/tutorials-and-howtos/howto-create-a-product-configurator.html)
- [Import file details](/docs/pbc/all/product-information-management/latest/base-shop/import-and-export-data/import-file-details-product-concrete-pre-configuration.csv.html) 

### CPQ integration blueprint {% include badge.html type="improvement" %}

Spryker now provides an official blueprint for integrating external CPQ (Configure, Price, Quote) solutions. Many B2B companies already rely on a CPQ vendor to configure products with many attributes, dependencies and complex rules. This blueprint gives implementation teams a documented, repeatable way to connect Spryker to CPQ solutions such as Tacton. It defines which system owns configuration, price, stock, and quotes, and recommends integration patterns based on what the CPQ vendor provides.

**Key capabilities:**

- Choose the right configurator pattern: embedded when the CPQ has a configurator UI, headless when it exposes a configuration API
- Choose how quotes are handled: Spryker Request for Quote by default, or the CPQ's own quote workflow, approvals, and proposal documents when it provides a Quote API
- Keep the CPQ configuration attached across cart, shopping list, wishlist, and order, with checkout guards for expired, withdrawn, or unapproved quotes and order export to the ERP

**Business benefits:**

- Speeds up CPQ integration projects with proven patterns instead of building from scratch
- Makes it easier for customers to adopt Spryker within their existing tech stack and CPQ investments
- Simplifies selling complex, configurable B2B products from configuration through quote to order

**Documentation:**
- [Integrating an external CPQ with Spryker](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration)  
- [Integrating an external CPQ with Spryker: technical deep dive](/docs/integrations/custom-building-integrations/external-cpq/guideline-external-cpq-integration-technical-deep-dive)

### B2B customer groups: discounts and catalog targeting {% include badge.html type="improvement" %}

Business admins can now target discounts and catalogs to customer groups. This makes it easier to apply shared commercial rules to account segments without setting them up individually for each customer. Existing customer-group membership can be reused for these assignments.

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/customer-groups-victor-voice.mp4||"
%}

**Key capabilities:**
- Target discounts to customer groups
- Apply group-targeted discounts automatically to accounts in the relevant group
- Target catalogs and product assortments to customer groups as part of catalog segmentation

**Business benefits:**
- Simplifies management of discounts and assortments for account segments
- Reduces dependence on external segmentation or project-specific customization
- Helps teams maintain commercial rules more consistently across customer groups

**Documentation:**
- [Customer groups overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview)
- [Install the B2B Customer Groups feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-b2b-customer-groups-feature) 
- [Manage Customer Groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/manage-in-the-back-office/manage-customer-groups) 
- [Edit product lists](/docs/pbc/all/product-information-management/latest/base-shop/manage-in-the-back-office/product-lists/edit-product-lists)  
- [Backend API: Manage companies and business units of customer groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/manage-using-glue-api/customers/backend-api-manage-companies-and-business-units-of-customer-groups.html)

### Back Office import/export: expanded configurable types and clearer errors {% include badge.html type="early-access,improvement" %}

Back Office import and export now cover more business objects and simplify catalog onboarding work. Teams can import and export categories, companies, business units, glossaries, and simple products, while also benefiting from clearer error reporting and ready-made import jobs. This reduces manual setup effort and helps operators start working with supplier data more quickly.

**Key capabilities:**
- Import and export simple products, categories, companies, business units, and glossaries
- Use pre-created import jobs, example CSV files, automatic category creation, and configurable price separators
- Synchronize category and merchant assignments through import and get clearer row-level success and error visibility

**Business benefits:**
- Reduces manual Back Office setup during onboarding and catalog migration
- Lowers the risk of data-entry and configuration errors at scale
- Speeds up demo preparation and operational setup with ready-to-use imports

**Documentation:**
- [Data Exchange Jobs feature overview](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview)
- [Back Office product CSV import and export feature overview](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview)
- [Back Office category CSV import and export feature overview](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/back-office-category-csv-import-and-export-feature-overview)
- [Back Office company business unit CSV import and export feature overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/company-account-feature-overview/back-office-company-business-unit-csv-import-and-export-feature-overview)
- [Back Office glossary CSV import and export feature overview](/docs/pbc/all/miscellaneous/latest/back-office-glossary-csv-import-and-export-feature-overview)

### Email Editor {% include badge.html type="early-access,feature" %}

Content managers, Back Office administrators, and developers can now edit platform emails in the Back Office.

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/email-editor.mp4||"
%}

**Key capabilities:**
- Different email versions for different stores and locales
- Drag and drop editor from the Back Office
- Twig and HTML editor from the Back Office

**Business benefits:**
- Cross-team collaboration made easier among admins, marketers and developers
- Highly flexible switch between a user-friendly 'What You See Is What You Get' (WYSIWYG) builder for marketing and content managers and a raw Twig/HTML code editor for developers
- Higher administrative control without requiring code changes


**Documentation:**
- [Email Template Management feature overview](/docs/pbc/all/emails/latest/email-template-management-feature-overview)
- [Install the Email Template Management feature](/docs/pbc/all/emails/latest/install-the-email-template-management-feature)

### Google Analytics: tracking of eCommerce events {% include badge.html type="feature" %}

Spryker now provides a standardized set of eCommerce tracking events aligned with Google best practices. This makes it easier to connect storefront activity to Google Analytics and collect reliable behavioral and transaction data without building custom tracking first. Customers can then use this data in Google Analytics to create their own reports and dashboards.

{% include carousel.html
images="
https://d2s0ynfc62ej12.cloudfront.net/docs/About/Releases/release-notes-202612/Google%20Analytics%20Events%20Tracking.png|Google Analytics events tracking|"
%}

**Key capabilities:**
- Provide standardized eCommerce tracking events aligned with Google Analytics expectations
- Enable out-of-the-box collection of behavioral and transaction data
- Support downstream reporting and dashboard creation in the customer's Google Analytics environment

**Business benefits:**
- Reduces implementation effort for analytics tracking
- Improves data consistency and trustworthiness for analysis
- Helps commerce teams optimize product performance, funnels, and conversion

**Documentation:**
- [Google Analytics Event Tracking](/docs/pbc/all/miscellaneous/latest/third-party-integrations/marketing-and-conversion/analytics/google-analytics/google-analytics-event-tracking) 

### Back Office dashboard restyling {% include badge.html type="improvement" %}

The Back Office dashboard has been redesigned to give operators and business admins a clearer daily overview and a more consistent first impression. It now provides a structured landing page with modern styling, key business signals, and direct access to frequent tasks. This helps users understand store performance faster and move into the right task with less navigation.

**Key capabilities:**
- Redesigned dashboard with a consistent visual system across the sidebar, header, and widgets
- Date range selector for 7, 30, or 90 days that updates all widgets on the page
- Quick actions and overview widgets for revenue, orders, order status, top products, and returns, including loading, empty, and error states

**Business benefits:**
- Improves the daily overview for Back Office operators and business admins
- Helps users move faster from dashboard insights to routine tasks
- Creates a more polished and credible experience for demos and stakeholder presentations

**Documentation:**
- [Upgrade the Chart module](/docs/pbc/all/back-office/latest/base-shop/install-and-upgrade/upgrade-the-chart-module)

### Storefront partial rendering: memoized and deferred page parts {% include badge.html type="improvement" %}

Storefront pages that update without a reload, such as the cart, used to render and send their whole content again after every action. Yves templates can now mark the parts of a page that do not need to be rendered or sent again, so the storefront returns only what changed and updates the page in place. The cart page is the first page that uses this mechanism, and other pages can opt in to it.

**Key capabilities:**
- Update only the changed page parts after a shopper action while keeping focus, scroll position, and typed text
- Load costly page parts and long lists only when they come into view
- Refresh related areas, such as the header cart, from the same response and run cart validation in the background

**Business benefits:**
- Speeds up everyday work with large carts for B2B buyers
- Reduces storefront load because unchanged content is not re-rendered or re-sent
- Provides a reusable foundation for partial page updates on other storefront pages

**Documentation:**
- [Partial rendering of async answers in Yves](/docs/dg/dev/frontend-development/latest/yves/partial-rendering-of-async-answers)
- [Upgrade the CartPage module](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-cartpage-module)

## Connected and AI-Enabled Platform

### AI Dev SDK is now generally available {% include badge.html type="feature" %}

The AI Dev SDK is now generally available. It makes AI coding assistants such as Claude Code and GitHub Copilot Spryker-aware, so development teams can set up, customize, fix, and upgrade Spryker projects faster. The SDK ships tested Spryker workflows, coding rules, and an MCP server that gives the assistant live access to the project's actual structure and data, so generated code fits the project from the start. Early adopters report up to 40% lower development costs and release cycles up to 8x faster.

**Key capabilities:**
- Guided workflows for project initialization, customization, bugfixing, feature installation, upgrades, performance profiling, and architecture documentation
- Spryker coding rules, a project context file, and a code review agent that checks changes against Spryker standards before they reach a pull request
- An MCP server with live access to transfer objects, module interfaces, OMS state machines, and read-only database queries
- Setup for Claude Code and GitHub Copilot CLI through a plugin, and for other AI assistants through a console command

**Business benefits:**
- Shortens onboarding and implementation time for partner and customer development teams
- Reduces rework because generated code follows Spryker conventions and the project's real structure
- Lowers the effort of recurring work such as feature installation, bugfixing, and upgrades

**Documentation:**
- [AI Dev SDK](/docs/dg/dev/ai/ai-dev/ai-dev)
- [Install the AI Dev SDK](/docs/dg/dev/ai/ai-dev/ai-dev-installation)
- [Workflows, Skills, and Agents](/docs/dg/dev/ai/ai-dev/ai-dev-workflows-skills-and-agents)

### Spryker Commerce Agent Layer [Buyer Experience] {% include badge.html type="early-access,feature" %}

Spryker provides a governed agent-consumption layer where buyers and company users connect external agents through consent and grant access only to approved actions. Authorized agents use task-oriented tools to read catalog data, customer-specific prices, carts, and order status, and to prepare or update carts for buyers to review and take to checkout in the shop. Agent reads, writes, and denied requests are logged and attributable, while customers can revoke access and use platform controls to block agents or limit request rates.

**Key capabilities:**
- Connect agents through consent and grant action-scoped access for each company user.
- Provide task-oriented tools for catalog data, customer-specific prices, carts, and order status.
- Log agent reads, writes, and denials with attribution, alongside revocation and platform controls.

**Business benefits:**
- Keep delegated agent activity attributable and within the actions buyers have approved.
- Let agents prepare carts while buyers retain control of the checkout handoff.
- Avoid bespoke integrations for each agent interface with a standard, documented tool contract.

**Documentation:**
- [Agentic commerce](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce)

### Single sign-on for API clients {% include badge.html type="feature" %}

API clients can now support sign-in through external identity providers such as Google or Azure AD and receive a standard storefront access token. This brings API authentication closer to the same SSO experience already available in other Spryker channels.

**Key capabilities:**
- New API endpoints to list providers, start sign-in, and exchange the authorization code for a token
- Mandatory PKCE protection for secure OAuth flows
- Channel-based provider configuration and shared customer identity resolution across channels

**Business benefits:**
- Makes API sign-in easier for mobile apps and single-page applications
- Supports a consistent customer identity across storefront and API channels
- Improves security by avoiding password handling in client applications

**Documentation:**
- [Glue API: Authenticate with an identity provider](/docs/pbc/all/oauth/latest/manage-using-glue-api/glue-api-authenticate-with-an-identity-provider)
- [Federated Authentication for the Storefront API and Backend API](/docs/pbc/all/oauth/latest/federated-authentication-for-the-storefront-and-backend-api)
- [Install Federated Authentication (SSO) for the Storefront API and Backend API](/docs/pbc/all/oauth/latest/install-and-upgrade/install-federated-authentication-for-the-storefront-and-backend-api)
- [Extend Federated Authentication (SSO) for the Storefront API and Backend API](/docs/pbc/all/oauth/latest/extend-federated-authentication-for-the-storefront-and-backend-api)

### AI Dev SDK: Feature Install Workflow {% include badge.html type="feature" %}

The AI Dev SDK now includes a guided workflow to install Spryker features into an existing project. It helps developers turn integration guides into a practical implementation flow, validate the setup against reference demo shops, and produce an install report for the team.

**Key capabilities:**
- Guided feature installation based on integration guides and capability discovery
- Validation against the reference demo shop for the same release
- Automated evidence collection, testing, and install reporting

**Business benefits:**
- Helps customer teams enable shipped features faster
- Reduces uncertainty and manual effort during feature setup
- Improves consistency of feature rollout across environments

**Documentation:**
- [Feature Install Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-feature-install-workflow)

### AI Dev SDK: Token optimization and predictable workflows {% include badge.html type="improvement" %}

We improved the AI Dev SDK to reduce token usage, increase workflow predictability, and add a structured technical specification workflow. The update helps developers get more consistent results with lower cost and clearer proof of completion.

**Key capabilities:**
- Lower token consumption across skills, agents, rules, and hooks
- Stronger script-based validation before workflows report completion
- New technical-specification skill with structured output and code-based naming

**Business benefits:**
- Reduces AI-assisted workflow cost and response time
- Improves trust in results through repeatable verification
- Speeds up solution design with consistent technical specifications

**Documentation:**
- [Project Starter Wizard](/docs/dg/dev/ai/ai-dev/ai-dev-project-starter-wizard)
- [Upgrade Workflow](/docs/dg/dev/ai/ai-dev/ai-dev-upgrade-workflow)
- [Demo Preparation Wizard](/docs/dg/dev/ai/ai-dev/ai-dev-demo-prep-wizard)
- [Workflows, Skills, and Agents: Development skills](/docs/dg/dev/ai/ai-dev/ai-dev-workflows-skills-and-agents.html#development-skills)
- [Technical Specification README](https://github.com/spryker-sdk/ai-dev/blob/master/plugins/spryker-ai-dev-sdk/skills/technical-specification/README.md)

### Temporary URLs for protected files {% include badge.html type="feature" %}

You can now generate temporary URLs for files stored in protected file systems such as private AWS S3 buckets. This allows applications and APIs to grant time-limited access to private files without making them public or streaming them through PHP.

**Key capabilities:**
- Generate pre-signed temporary URLs for private files
- Configure expiration time and adapter-specific response options
- Clear exception handling for adapters that do not support temporary URLs

**Business benefits:**
- Keeps sensitive files private while still allowing secure access
- Reduces application load by letting the storage provider serve files directly
- Replaces custom project-specific S3 implementations with one standard API

**Documentation:**
- [Generate temporary URLs with FlySystem](/docs/dg/dev/backend-development/data-manipulation/data-ingestion/structural-preparations/file-system#generate-temporary-urls)

## Efficient and Flexible Cloud Foundation

### Faster application deployment pipelines {% include badge.html type="early-access,feature" %}

We introduced Deployment Pipeline version 2 as an Early Access capability to help reduce deployment duration and improve deployment productivity. The update focuses on faster pipeline execution and better operational visibility.

The new versions will be rolled out to your environments in December 2026 - January 2027.

**Key capabilities:**
- 30–40% faster deployment pipeline execution through pipeline optimizations and parallelized steps
- Improved deployment visibility, including failure notifications

**Business benefits:**
- Shortens deployment times and helps teams deliver changes faster
- Improves awareness of deployment failures so teams can react sooner

**Documentation & Releases:**
- [Docker SDK - build process optimizations](https://github.com/spryker/docker-sdk/releases/tag/1.84.0)
- [Deployment pipelines](/docs/ca/dev/configure-deployment-pipelines/deployment-pipelines)
- [Configure deployment pipeline notifications](/docs/ca/dev/configure-deployment-pipelines/configure-deployment-pipeline-notifications)

### Maintenance and service updates {% include badge.html type="improvement" %}

We delivered routine maintenance and service updates to keep the platform stable, secure, and ready for continued growth.

**Key capabilities:**
- Initial support for RabbitMQ 4.3 and 4.4 in Docker SDK
- Updated New Relic and Tideways agents and PHP extensions

**Business benefits:**
- Helps maintain a secure and stable cloud environment

**Releases:**
- [Docker SDK Release](https://github.com/spryker/docker-sdk/releases/tag/1.84.0)
- [PHP Images 20261210](/docs/about/all/releases/image-releases/spryker-php/release-notes-spryker-php-20261210.html)
- [RabbitMQ Images](/docs/about/all/releases/image-releases/rabbitmq/release-notes-spryker-rabbitmq-20261210.html)

### Platform stability and performance improvements {% include badge.html type="improvement" %}

We introduced a set of stability and performance improvements across queue and event processing, storage publishing, data imports, order management, and platform dependencies. The updates reduce operational overhead and improve processing efficiency for high-volume workloads.

**Key capabilities:**
- Optimized event processing to reduce unnecessary worker overhead when event logging is disabled, and improved queue and message-processing efficiency for heavy workloads and high-volume operations
- Improved OpenTelemetry behavior for long-running CLI processes, with better control of span-processing memory usage in queue workers, imports, and other long-running jobs
- Modernized platform internals, including dependency cleanup and support for newer container standards
- Reduced memory consumption during storage publishing by avoiding unnecessary full product-offer loading for event batches without relevant links, and by better-bounded category-to-product fan-out, while preserving cleanup behavior for stale storage entries
- Better coordination between transaction commit and event publishing during data import, so events are not processed before database changes are committed, including when queue workers run alongside imports
- Correct reservation recalculation per order item during bulk OMS processing, with reduced risk of long-running database locks during condition checks and improved checkout stability for large batches
- More efficient product price imports through improved transaction handling, fewer repetitive lookups, and better handling of price store records during price changes
- Reuse of the store-to-warehouse mapping during product stock imports instead of per-row reloading, reducing repeated database and PHP processing in multi-warehouse setups
- Addressed a reliability gap in storage synchronization for query-container-based exporters, including better visibility into incomplete exports, safer handling guidance for tables with primary-key gaps, and a clearer fallback strategy

**Business benefits:**
- Reduces the risk of queue congestion, queue stalls, and platform slowdowns during heavy operations
- Helps prevent failed checkouts caused by lock wait timeouts and reduces the risk of reservation drift
- Improves publish-and-sync stability for large catalogs
- Helps prevent out-of-memory failures
- Speeds up large product price imports
- Improves overall system efficiency, reliability, and dependency-related security transparency

**Documentation & Releases:**
- [General performance guidelines](/docs/dg/dev/guidelines/performance-guidelines/general-performance-guidelines.html)
- [Update to the latest code releases](https://api.release.spryker.com/release-history)

