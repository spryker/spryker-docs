---
title: AiFoundation module Overview
description: Integrate AI foundation providers into the Spryker application
last_updated: Dec 16, 2026
keywords: foundation, ai, neuron, prompt, aiconfiguration, openai, anthropic, bedrock, aws, ollama, gemini, deepseek, huggingface, mistral, grok, azure-openai, agent, chat history, conversation, audit, logging, tracking
template: howto-guide-template
label: early-access
related:
  - title: Use AI tools with the AiFoundation module
    link: docs/dg/dev/ai/ai-foundation/ai-foundation-tool-support.html
  - title: Use structured responses with the AiFoundation module
    link: docs/dg/dev/ai/ai-foundation/ai-foundation-transfer-response.html
  - title: Manage conversation history with the AiFoundation module
    link: docs/dg/dev/ai/ai-foundation/ai-foundation-conversation-history.html
  - title: AI workflow orchestration with state machines
    link: docs/dg/dev/ai/ai-foundation/ai-foundation-workflow-state-machine.html
  - title: AI Interaction Audit Logs
    link: docs/dg/dev/ai/ai-foundation/ai-foundation-audit-logs.html
---

This document describes how to integrate and use the AiFoundation module to interact with various AI providers in your Spryker application. The AiFoundation module provides a unified interface for working with multiple AI providers, such as OpenAI, Anthropic Claude, AWS Bedrock, and others.

The AiFoundation module uses a Zed-backed architecture where the client provides a simple interface that delegates all processing to the Zed facade. This design enables centralized management of AI configurations, conversation history persistence, and tool execution.

## Architecture

The AiFoundation module uses a two-layer architecture:

- **Client Layer**: Provides a simple `AiFoundationClientInterface` that serves as the entry point for AI interactions
- **Zed Layer**: Contains the `AiFoundationFacade` that handles all business logic including:
  - AI configuration resolution
  - Vendor adapter plugin delegation
  - Conversation history persistence and retrieval
  - Tool execution and invocation tracking
  - Structured response validation and mapping

The client delegates all processing to the Zed facade through a request stub, ensuring centralized management of AI operations and database persistence.

## Install the AiFoundation module

1. Require the package:

   ```bash
   composer require spryker/ai-foundation
   ```

2. Generate transfers:

   ```bash
   console transfer:generate
   ```

## Configure AI providers

Configure AI providers in a dedicated configuration file. The module uses the `AI_CONFIGURATIONS` constant to define one or more AI configurations.

{% info_block infoBox "Best practice" %}

Create a separate configuration file for AI settings to keep your configuration organized and maintainable.

{% endinfo_block %}

{% info_block warningBox "Security" %}

Store API keys as environment variables, not in configuration files. For Spryker Cloud, use the parameter store to manage sensitive credentials. For details, see [Add variables in the parameter store](/docs/ca/dev/add-variables-in-the-parameter-store.html).

{% endinfo_block %}

1. Create a new configuration file `config/Shared/config_ai.php`:

   ```php
   <?php

   use Spryker\Shared\AiFoundation\AiFoundationConstants;

   // AI provider configurations
   $config[AiFoundationConstants::AI_CONFIGURATIONS] = [
       // Your AI configurations will be defined here
   ];
   ```

2. Include the AI configuration file in your main configuration file (for example, `config/Shared/config_default.php`):

   ```php
   <?php

   require 'config_ai.php';
   ```

Alternatively, you can define AI configurations directly in `config/Shared/config_default.php` if you prefer a single configuration file approach.

### Configuration structure

Each AI configuration requires:
- `provider_name`: The AI provider identifier (required)
- `provider_config`: Provider-specific configuration (required)
- `system_prompt`: Default system prompt for the AI provider

### Default configuration

The module automatically uses the configuration named `AI_CONFIGURATION_DEFAULT` when you do not specify a configuration in the `PromptRequest`. Define at least one default configuration:

```php
<?php

use Spryker\Shared\AiFoundation\AiFoundationConstants;

$config[AiFoundationConstants::AI_CONFIGURATIONS] = [
    AiFoundationConstants::AI_CONFIGURATION_DEFAULT => [
        'provider_name' => AiFoundationConstants::PROVIDER_OPENAI,
        'provider_config' => [
            'key' => getenv('OPENAI_API_KEY'),
            'model' => 'gpt-4o',
        ],
        // Resolved at runtime from Configuration Management
        'system_prompt' => AiFoundationConstants::CONFIGURATION_REFERENCE_PREFIX . 'ai_commerce:backoffice_assistant:general:system_prompt',
    ],
];
```

Any string value prefixed with `configuration::` (`AiFoundationConstants::CONFIGURATION_REFERENCE_PREFIX`) is resolved at runtime via the [Configuration Management](/docs/dg/dev/backend-development/configuration-management.html) module. 
This lets admin users update AI settings—model, API key, system prompt—from the Back Office without a code deployment.

### HTTP client settings

AiFoundation sends requests to all providers except AWS Bedrock with the Guzzle HTTP client. To change the timeouts or add request headers, set `httpOptions` in `provider_config`:

<div class="width-100">

| OPTION | DEFAULT | DESCRIPTION |
|---|---|---|
| `timeout` | `60` | Maximum duration of a request in seconds. |
| `connectTimeout` | `10` | Maximum time to connect to the provider in seconds. |
| `headers` | `[]` | Additional request headers. |

</div>

For an example, see [OpenAI](#openai).

## Provider configuration examples

### OpenAI

```php
'openai-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_OPENAI,
    'provider_config' => [
        'key' => getenv('OPENAI_API_KEY'), // required
        'model' => 'gpt-4o', // required
        'parameters' => [], // optional
        'httpOptions' => [ // optional
            'timeout' => 60,
            'connectTimeout' => 5,
            'headers' => [],
        ],
    ],
    'system_prompt' => 'You are a helpful assistant.', // optional
],
```

### Anthropic Claude

```php
'anthropic-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_ANTHROPIC,
    'provider_config' => [
        'key' => getenv('ANTHROPIC_API_KEY'), // required
        'model' => 'claude-sonnet-4-20250514', // required
        'version' => '2023-06-01', // optional
        'max_tokens' => 8192, // optional
        'parameters' => [], // optional
        'httpOptions' => [ // optional
            'timeout' => 60,
        ],
    ],
],
```

### AWS Bedrock

AWS credentials are automatically loaded from environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_SESSION_TOKEN`.

```php
'bedrock-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_BEDROCK,
    'provider_config' => [
        'model' => 'eu.anthropic.claude-sonnet-4-20250514-v1:0', // required
        'bedrockRuntimeClient' => [ // required
            'region' => 'eu-west-1', // required
            'version' => 'latest', // optional
        ],
    ],
    'system_prompt' => 'You are a helpful assistant.', // optional
],
```

### Ollama (local/self-hosted)

If Ollama runs outside the Docker SDK on macOS, use `http://host.docker.internal:11434/api` as the URL to access the host machine from within Docker containers.

```php
'ollama-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_OLLAMA,
    'provider_config' => [
        'url' => 'http://host.docker.internal:11434/api', // required - use host.docker.internal for Mac when Ollama runs outside Docker
        'model' => 'llama3.2', // required
        'parameters' => [], // optional
        'httpOptions' => [ // optional
            'timeout' => 60,
            'connectTimeout' => 5,
        ],
    ],
],
```

#### Run Ollama with Docker SDK

To run Ollama as a service within the Spryker Docker SDK:

1. Create an `ollama.yml` file in your project root:

   ```yaml
   version: '3.8'

   services:
       ollama:
           image: ollama/ollama:latest
           environment:
               OLLAMA_HOST: "0.0.0.0:11435"
           volumes:
               - ./data/tmp/ollama_data:/root/.ollama
           networks:
               - private
               - public
   ```

2. Reference the Ollama compose file in your `deploy.dev.yml`:

   ```yaml
   compose:
       yamls: ['./ollama.yml']
   ```

3. Update your AI configuration to use the Ollama service URL:

   ```php
   'ollama-config' => [
       'provider_name' => AiFoundationConstants::PROVIDER_OLLAMA,
       'provider_config' => [
           'url' => 'http://ollama:11435/api', // use service name when running inside Docker SDK
           'model' => 'llama3.2',
       ],
   ],
   ```

4. Deploy the changes:

   ```bash
   docker/sdk boot deploy.dev.yml
   docker/sdk up
   ```

5. Pull the required Ollama model:

   ```bash
   docker/sdk cli exec -c ollama ollama pull llama3.2
   ```

The Ollama data is stored in the `./data/tmp/ollama_data` directory, which you should exclude from version control (.gitignore or .dockerignore).

### Google Gemini

```php
'gemini-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_GEMINI,
    'provider_config' => [
        'key' => getenv('GEMINI_API_KEY'), // required
        'model' => 'gemini-2.0-flash', // required
        'parameters' => [], // optional
    ],
],
```

### Deepseek

```php
'deepseek-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_DEEPSEEK,
    'provider_config' => [
        'key' => getenv('DEEPSEEK_API_KEY'), // required
        'model' => 'deepseek-chat', // required
        'parameters' => [], // optional
    ],
],
```

### HuggingFace

```php
'huggingface-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_HUGGINGFACE,
    'provider_config' => [
        'key' => getenv('HUGGINGFACE_API_KEY'), // required
        'model' => 'meta-llama/Llama-3.3-70B-Instruct', // required
        'parameters' => [], // optional
    ],
],
```

### Mistral AI

```php
'mistral-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_MISTRAL,
    'provider_config' => [
        'key' => getenv('MISTRAL_API_KEY'), // required
        'model' => 'mistral-large-latest', // required
        'parameters' => [], // optional
    ],
],
```

### xAI Grok

```php
'grok-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_GROK,
    'provider_config' => [
        'key' => getenv('XAI_API_KEY'), // required
        'model' => 'grok-2-latest', // required
        'parameters' => [], // optional
    ],
],
```

### Azure OpenAI

The provider uses the Azure OpenAI v1 API, which has no API version. Set `endpoint` to the URL of your Azure OpenAI resource without a path, because the provider adds `/openai/v1` to it.

The provider sends `key` in the `api-key` header, so use the API key of the resource. A Microsoft Entra ID access token in `key` does not work.

```php
'azure-openai-config' => [
    'provider_name' => AiFoundationConstants::PROVIDER_AZURE_OPEN_AI,
    'provider_config' => [
        'key' => getenv('AZURE_OPENAI_API_KEY'), // required
        'endpoint' => 'https://your-resource.openai.azure.com', // required
        'model' => 'your-deployment-name', // required
        'parameters' => [], // optional
    ],
],
```

## Use the AiFoundation facade

### Basic usage

```php
<?php

namespace Pyz\Zed\YourModule\Business;

use Generated\Shared\Transfer\PromptMessageTransfer;
use Generated\Shared\Transfer\PromptRequestTransfer;
use Spryker\Zed\AiFoundation\Business\AiFoundationFacadeInterface;

class YourBusinessModel
{
    public function __construct(
        protected AiFoundationFacadeInterface $aiFoundationFacade
    ) {
    }

    public function generateContent(string $userMessage): string
    {
        $promptRequest = (new PromptRequestTransfer())
            ->setPromptMessage(
                (new PromptMessageTransfer())->setContent($userMessage)
            );

        $response = $this->aiFoundationFacade->prompt($promptRequest);

        return $response->getMessage()->getContent();
    }
}
```

### Using a specific configuration

Specify a configuration name to use a configuration other than the default:

```php
$promptRequest = (new PromptRequestTransfer())
    ->setAiConfigurationName('anthropic-config')
    ->setPromptMessage(
        (new PromptMessageTransfer())->setContent('Explain Spryker modules')
    );

$response = $this->aiFoundationFacade->prompt($promptRequest);
```

### Multiple configurations example

Configure multiple AI providers for different use cases in your application:

```php
<?php

use Spryker\Shared\AiFoundation\AiFoundationConstants;

$config[AiFoundationConstants::AI_CONFIGURATIONS] = [
    AiFoundationConstants::AI_CONFIGURATION_DEFAULT => [
        'provider_name' => AiFoundationConstants::PROVIDER_OPENAI,
        'provider_config' => [
            'key' => getenv('OPENAI_API_KEY'),
            'model' => 'gpt-4o',
        ],
    ],
    'fast-responses' => [
        'provider_name' => AiFoundationConstants::PROVIDER_OPENAI,
        'provider_config' => [
            'key' => getenv('OPENAI_API_KEY'),
            'model' => 'gpt-4o-mini',
        ],
        'system_prompt' => 'Provide concise, brief responses.',
    ],
];
```

## Available provider constants

The module provides the following provider constants in `AiFoundationConstants`:

- `PROVIDER_OPENAI` - OpenAI (ChatGPT)
- `PROVIDER_ANTHROPIC` - Anthropic Claude
- `PROVIDER_BEDROCK` - AWS Bedrock Runtime
- `PROVIDER_GEMINI` - Google Gemini
- `PROVIDER_DEEPSEEK` - Deepseek AI
- `PROVIDER_HUGGINGFACE` - HuggingFace
- `PROVIDER_MISTRAL` - Mistral AI
- `PROVIDER_OLLAMA` - Ollama (local/self-hosted)
- `PROVIDER_GROK` - xAI Grok
- `PROVIDER_AZURE_OPEN_AI` - Azure OpenAI

## Transfer objects

### PromptRequest

This transfer contains the request data for AI interaction:

- `promptMessage` (PromptMessage, required): The message to send to the AI
- `aiConfigurationName` (string, optional): The configuration name to use. If not provided, uses `AI_CONFIGURATION_DEFAULT`
- `structuredMessage` (object, optional): A Transfer object that defines the expected response structure for structured responses
- `toolSetName` (string[], optional): Array of tool set names to make available to the AI. For details, see [Use AI tools with the AiFoundation module](/docs/dg/dev/ai/ai-foundation/ai-foundation-tool-support.html)
- `conversationReference` (string, optional): Unique identifier for multi-turn conversations. When provided, the message is persisted in conversation history and previous messages are automatically included in the request context. For details, see [Manage conversation history with the AiFoundation module](/docs/dg/dev/ai/ai-foundation/ai-foundation-conversation-history.html)
- `maxRetries` (int, optional): Maximum number of retry attempts for failed requests. Default is 0

### PromptMessage

This transfer represents a message in the conversation:

- `content` (string): The text content of the message
- `contentData` (array, optional): Additional structured data
- `attachments` (Attachment[], optional): File or image attachments
- `reasoning` (string, optional): Model chain-of-thought reasoning returned alongside the response. Only populated when the provider returns reasoning blocks (for example, Anthropic extended thinking). `null` when the provider does not return reasoning.

### PromptResponse

This transfer contains the AI response:

- `message` (PromptMessage): The AI's response message
- `isSuccessful` (bool): Whether the request was successful
- `errors` (array, optional): Array of error messages if the request failed
- `toolInvocations` (ToolInvocation[], optional): Array of tool invocations made by the AI during response generation

### Attachment

This transfer represents a file or image attachment:

- `type` (string): Type of attachment (use `AiFoundationConstants::ATTACHMENT_TYPE_IMAGE` or `ATTACHMENT_TYPE_DOCUMENT`)
- `content` (string): The content—URL, Base64-encoded data, or a provider-hosted file ID
- `contentType` (string): Content type format: `ATTACHMENT_CONTENT_TYPE_URL`, `ATTACHMENT_CONTENT_TYPE_BASE64`, or `ATTACHMENT_CONTENT_TYPE_ID` (for provider-hosted file references such as OpenAI or Anthropic Files API IDs)
- `mediaType` (string): MIME type (for example, `image/png`, `application/pdf`)
- `filename` (string, optional): Original filename for document attachments. Only set when the type is `document` and the caller provides it.

{% info_block warningBox "AWS Bedrock limitation" %}

AWS Bedrock does not support URL-based attachments. When using AWS Bedrock as the provider, use `ATTACHMENT_CONTENT_TYPE_BASE64` to pass image or document content as Base64-encoded data instead of a URL.

{% endinfo_block %}

### ToolInvocation

This transfer contains information about a tool invocation made by the AI:

- `name` (string): The name of the tool that was invoked
- `arguments` (array): The arguments passed to the tool
- `result` (string): The result returned by the tool execution
- `content` (string, optional): Assistant text emitted alongside the tool call (for example, "I will use the calculator now."). `null` when the model did not produce accompanying text.
- `reasoning` (string, optional): Model chain-of-thought reasoning emitted alongside the tool call. `null` when the provider does not return reasoning blocks.

### StructuredMessage

Define the expected structure (`structuredMessage` property) of the AI response for structured responses. This is a Spryker Transfer object that you can customize based on your requirements.

### Conversation History

Conversation history is created by `conversationReference` and persisted in the database using the `spy_ai_conversation_history` table. When you provide a `conversationReference` in a prompt request, all messages are automatically stored and previous messages are retrieved to maintain conversation context. For complete details, see [Manage conversation history with the AiFoundation module](/docs/dg/dev/ai/ai-foundation/ai-foundation-conversation-history.html). 

## Upgrade from version 0.10.x to 0.11.0

Version 0.11.0 moves the AiFoundation module from `neuron-core/neuron-ai` 3.x to `^4.1.34`. Version 4.1.34 fixes the security advisories `PKSA-7sbw-27r2-rksy` and `PKSA-v9n6-t7d1-c4nb`, which affect all 3.x versions. Composer 2.9 and later blocks package versions with known security advisories by default, so `composer update` and `composer require` cannot install AiFoundation 0.10.x.

### Update the module

```bash
composer require spryker/ai-foundation:"^0.11.0" --update-with-dependencies
```

- If your project uses `spryker-feature/ai-commerce`, update it in the same command to a version that requires `spryker/ai-foundation` `^0.11.0`.
- If the `composer.json` file of your project requires `neuron-core/neuron-ai`, add `neuron-core/neuron-ai:"^4.1.34"` to the same command. The `--update-with-dependencies` option does not update packages that your project requires directly.
- AiFoundation now requires `spryker/guzzle`, because NeuronAI 4.x does not install Guzzle. Composer installs it automatically.

### Adjust project customizations

Tool plugins, tool set plugins, and calls of `AiFoundationFacade` and `AiFoundationClient` need no changes. Check your project for the following customizations:

<div class="width-100">

| CUSTOMIZATION | REQUIRED CHANGE |
|---|---|
| A class extends `NeuronVendorAiAdapter` from the Client or Zed layer | Adjust the overridden protected methods to the new signatures. Tool calls are now `NeuronAI\Tools\ToolCall` objects, and the methods that run tools get the `$neuronTools` argument. The methods `setToolsToProvider()` and `setToolResult()` are removed. Use `getNeuronTools()` to get the tools, and `ToolCall::setResult()` to set a tool result. The provider methods `chat()` and `structured()` now return a `NeuronAI\Providers\ProviderResponse` object, and the generator of `stream()` returns one when it ends. Call `message()` on it to get the message. |
| A class extends `NeuronAiToolMapper`, `ClientNeuronAiToolMapper`, or the Zed `NeuronAiMessageMapper` | Create tools with `Spryker\Shared\AiFoundation\VendorAdapter\NeuronAI\Tool\CallableTool` instead of `NeuronAI\Tools\Tool` and `setCallable()`. To read the tool calls of a message, use `getToolCalls()` instead of `getTools()`. |
| A class implements `ChatHistoryResolverInterface` | Return `Spryker\Shared\AiFoundation\VendorAdapter\NeuronAI\ChatHistory\ChatHistoryInterface` from `resolve()`. |
| A class extends `DbChatHistory` or `GatewayChatHistory` | Adjust it to the new parent class, `Spryker\Shared\AiFoundation\VendorAdapter\NeuronAI\ChatHistory\AbstractChatHistory`. NeuronAI methods such as `trimHistory()`, `onTrimHistory()`, and `getLastMessage()` are no longer available. |
| A class extends or creates `DbChatHistory`, `GatewayChatHistory`, `DbChatHistoryResolver`, or `GatewayChatHistoryFactory` | Pass the new required constructor parameters `NeuronAI\Chat\History\HistoryTrimmerInterface $historyTrimmer` and `NeuronAI\Chat\Messages\MessageDeserializer $messageDeserializer`. They come before the optional parameters. |
| `provider_config` contains a NeuronAI `httpClient` object | Use the 4.x namespace: `NeuronAI\HttpClient\Guzzle\GuzzleHttpClient` instead of `NeuronAI\HttpClient\GuzzleHttpClient`. |
| `provider_config` of Azure OpenAI contains `version` or a Microsoft Entra ID access token in `key` | Remove `version`, because the module ignores it. Set `key` to the API key of the resource. For details, see [Azure OpenAI](#azure-openai). |
| Project code uses NeuronAI classes directly | Follow the upgrade guides in `vendor/neuron-core/neuron-ai/upgrade`. For example, `NeuronAI\Tools\Tool` is now abstract, so you must extend it instead of creating an instance of it. |

</div>

### Check saved conversations

Conversations that version 0.10.x saved stay readable, so you do not need to migrate data. Version 0.11.0 saves new messages in a different format. Version 0.10.x does not read the metadata of these messages, for example, the reasoning data of the AI provider. If you downgrade, start new conversations.

### Check token usage and costs

For Anthropic and AWS Bedrock, the number of input tokens now includes the tokens that the provider reads from and writes to the prompt cache. If your requests use the prompt cache, the token numbers and the estimated costs in the [Audit Logs](/docs/dg/dev/ai/ai-foundation/ai-foundation-audit-logs.html) can increase after the upgrade.

### Check changed behavior

The following behavior changes without a change in your project code:

- If an AI stream is interrupted, `streamPrompt()` returns `isSuccessful=false`. For details, see [Handle an interrupted stream](/docs/dg/dev/ai/ai-foundation/ai-foundation-stream-prompt.html#handle-an-interrupted-stream).
- If the model sends invalid JSON in the tool arguments, the prompt returns an error. Earlier versions ran the tool with empty arguments.
- If a conversation is longer than the context window, the history can keep fewer messages than before. For details, see [Context window](/docs/dg/dev/ai/ai-foundation/ai-foundation-conversation-history.html#context-window).

## About NeuronAI framework

The AiFoundation module uses the [NeuronAI PHP agentic framework](https://docs.neuron-ai.dev/) under the hood. NeuronAI provides the foundational infrastructure for AI provider integrations.

The Spryker AiFoundation client is designed for simple use cases where you need to send prompts to AI providers and receive responses. This covers most common AI integration scenarios in e-commerce applications.

For advanced agentic solutions that require complex workflows, multi-agent systems, or custom AI behaviors, you can use the [NeuronAI framework](https://docs.neuron-ai.dev/) directly in your project code. However, note that Spryker does not officially support direct usage of NeuronAI APIs outside of the AiFoundation module. If you choose to use NeuronAI directly, you are responsible for maintenance and compatibility with future versions.
