---
title: Deployment pipeline notifications
description: Get notified by email or through your own systems when a deployment in your Spryker Cloud environment fails, so your team can react right away.
template: concept-topic-template
last_updated: Dec 1, 2026
related:
  - title: Deployment pipelines
    link: docs/ca/dev/configure-deployment-pipelines/deployment-pipelines.html
  - title: Deploy in a staging environment
    link: docs/ca/dev/deploy-in-a-staging-environment.html
  - title: Deploy in a production environment
    link: docs/ca/dev/deploy-in-a-production-environment.html
  - title: Using the Support Hub
    link: docs/about/all/support/using-the-support-hub.html
---

A failed deployment can block a release or leave an environment on an older version of your shop. Deployment pipeline notifications tell your team about a failed deployment when it happens, so you can start investigating right away instead of discovering the problem later in the AWS Management Console.

For each environment, Spryker sends a short message to the email addresses and systems you choose whenever a deployment pipeline fails. You can also get notified about other pipeline events, for example when a deployment succeeds.

## Benefits

- **Faster reaction to failed deployments:** Your team learns about a failed deployment without checking the pipeline status manually.
- **The right people stay informed:** Send notifications to team members, a shared mailbox, or a channel email address, separately for each environment.
- **Integration with your own tools:** Send notifications to an HTTPS endpoint of your own system, such as an incident management tool.
- **Confirmation of successful releases:** Optionally, get notified when a deployment starts or succeeds, not only when it fails.

## Which deployments send notifications

Notifications cover the normal and destructive deployment pipelines of each environment. For details about these pipelines, see [Deployment pipelines](/docs/ca/dev/configure-deployment-pipelines/deployment-pipelines.html).

Other pipelines, such as Build, Rollout Scheduler, ECS Updater, and the maintenance mode pipelines, do not send notifications.

## What a notification looks like

Each notification names the pipeline and its state, and links to the pipeline execution in the AWS Management Console:

```text
Deployment FAILED: NORMAL_Deploy_Spryker_<project>
Account: 123456789012 (eu-central-1)
Time: 2026-11-25T11:47:17Z
Execution ID: <execution-id>
Details: https://eu-central-1.console.aws.amazon.com/codesuite/codepipeline/pipelines/NORMAL_Deploy_Spryker_<project>/executions/<execution-id>/timeline?region=eu-central-1
```

Emails arrive from the sender `Spryker deployments - <project>`, where `<project>` is your project name, with the subject `AWS Notification Message`. You can use the sender name to set up email filter rules.

The notification shows which pipeline failed, but not which stage failed or why. To find the cause, open the link in the notification and check the pipeline execution.

## What you can configure

You can configure notifications separately for each environment:

| Setting | What it controls | Default |
| --- | --- | --- |
| Email recipients | The email addresses that receive notifications. | No recipients |
| HTTPS endpoints | The URLs of your own systems that receive notifications. | No endpoints |
| Pipeline states | The pipeline events that send a notification. The same states apply to all deployment pipelines of the environment. | `FAILED` |

A pipeline state describes where a deployment is in its run, for example started, succeeded, or failed. Each time a deployment reaches one of the states you choose, a notification is sent. You can choose any of the following states:

<div class="width-100">

| State | What it means |
| --- | --- |
| `STARTED` | A deployment has started, for example because someone released a change or a new commit triggered the pipeline. |
| `SUCCEEDED` | All stages of the deployment finished successfully, and the new version of your application is deployed. |
| `FAILED` | A stage of the deployment failed, and the deployment did not finish. |
| `STOPPING` | Someone stopped a running deployment, and the pipeline is finishing or abandoning the steps that are still in progress. |
| `STOPPED` | A stopped deployment has finished stopping and no longer runs. |
| `CANCELED` | The deployment was canceled because the pipeline configuration changed while the deployment was running. |
| `SUPERSEDED` | A newer deployment overtook this one. While this deployment was waiting to enter the next stage, a newer deployment of the same pipeline moved ahead, so this deployment does not continue. This typically happens when several changes are released shortly after one another. |
| `RESUMED` | Someone retried a failed stage, and the deployment continues from that stage. |

</div>

Most teams keep the default, `FAILED`. To confirm that each release went live, add `SUCCEEDED`. To learn about every deployment that does not finish, add `STOPPED`, `CANCELED`, and `SUPERSEDED`.

The message text, the sender name, and the pipelines that send notifications cannot be changed.

## Request notifications

Spryker manages the configuration of your environments, so Spryker support sets up notifications for you. You cannot add or remove recipients yourself. By default, notifications for failed deployments are enabled, but no recipients are configured, so nobody receives them until you request recipients.

To request notifications, do the following:

1. In the [Support Hub](/docs/about/all/support/using-the-support-hub.html), create an **Infrastructure Change Request and Access Management** ticket.
2. In the ticket, provide the following details:
   - The environments to configure, for example your staging and production environments.
   - The email addresses that should receive notifications.
   - Optional: The HTTPS endpoints that should receive notifications.
   - Optional: The pipeline states that should send notifications, if you want more than `FAILED`.
3. After support confirms the change, make sure that every recipient confirms the subscription.

To change recipients or pipeline states later, create a ticket of the same type.

## Confirm the subscription

Before a recipient receives any notifications, the subscription needs to be confirmed. This makes sure that nobody receives notifications they did not agree to.

- **Email recipients:** Each address receives a confirmation email from AWS. To start receiving notifications, open the email and click **Confirm subscription**. If you use a shared mailbox or a channel email address, for example of a Microsoft Teams channel, someone needs to open the confirmation email in that mailbox or channel and confirm it.
- **HTTPS endpoints:** Each endpoint receives a confirmation request, which your system needs to confirm. For details, see [Requirements for HTTPS endpoints](#requirements-for-https-endpoints).

## If you already receive deployment emails

If deployment emails were set up for your environment before, the same email addresses also receive deployment pipeline notifications. These notifications are a separate subscription, so each address receives a confirmation email and needs to confirm it.

If both kinds of emails are enabled for the same pipeline, recipients receive two emails for one failed deployment. To avoid duplicates, ask support to turn off the earlier deployment emails.

## Stop receiving notifications

To stop notifications for an email address, create an **Infrastructure Change Request and Access Management** ticket in the [Support Hub](/docs/about/all/support/using-the-support-hub.html) and ask support to remove the address.

Do not use the unsubscribe link in a notification email. It stops notifications only until Spryker next updates the configuration of your environment. After that, the subscription is created again, and the recipient receives a new confirmation email.

## Requirements for HTTPS endpoints

Notifications are delivered by Amazon Simple Notification Service (Amazon SNS). To receive them, your HTTPS endpoint needs to do the following:

- Confirm the subscription request that it receives after support adds the endpoint.
- Accept messages in the Amazon SNS JSON format. The notification text is in the `Message` field.

For details, see [Subscribing an HTTP/S endpoint to an Amazon SNS topic](https://docs.aws.amazon.com/sns/latest/dg/sns-http-https-endpoint-as-subscriber.html) in the AWS documentation.

Because of these requirements, incoming webhooks of chat tools, such as Slack or Microsoft Teams, cannot receive notifications directly. To post notifications to a chat channel, add the email address of the channel as an email recipient.
