---
title: IAM access
description: AWS IAM based access to Spryker Cloud services
template: howto-guide-template
last_updated: Dec 01, 2026
related:
  - title: Connect to AWS CLI with an IAM user
    link: docs/ca/dev/access/connecting-to-aws-console-and-cli-with-an-iam-user.html
  - title: Connect to services via SSH access
    link: docs/ca/dev/access/connect-to-services-via-ssh.html
---

{% info_block infoBox %}

Warning: IAM access is being phased out in favor of SSO access. Once your project is onboarded to SSO, use your SSO user instead of IAM credentials.

{% endinfo_block %}

## What is IAM

**Identity and Access Management (IAM)** provides user-specific credentials to access project services.

## Prerequisites

You need an IAM user created for your environment. See [User management (IAM)](/docs/ca/dev/cloud-hub/user-management.html) for details on requesting or managing IAM credentials.

## Accessing services

- **AWS Management Console**: Sign in via your account-specific sign-in URL (`https://{AWS_ACCOUNT_ID}.signin.aws.amazon.com/console/`) using your IAM username, password, and MFA code. See [Connect to AWS Console and CLI with an IAM user](/docs/ca/dev/access/connecting-to-aws-console-and-cli-with-an-iam-user.html) for details
- **AWS CLI**: Generate static access keys in the AWS Console and request temporary MFA-authenticated session credentials via AWS STS. See [Connect to AWS Console and CLI with an IAM user](/docs/ca/dev/access/connecting-to-aws-console-and-cli-with-an-iam-user.html) for setup steps
- **Jenkins and RabbitMQ**: Connect via Bastion VPN or [SSH tunnel](/docs/ca/dev/access/connect-to-services-via-ssh.html) to the target environment to access these services