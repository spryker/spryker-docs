---
title: Access
last_updated: Dec 1, 2026
description: Learn how your team signs in to Spryker Cloud environments with SSO or IAM users, which AWS permissions apply, and how to connect to services via SSH.
template: concept-topic-template
redirect_from:
  - /docs/cloud/dev/spryker-cloud-commerce-os/access/access.html
---

Your team can sign in to Spryker Cloud environments in two ways:

- **SSO user:** One user signs in to the AWS Management Console, AWS CLI, VPN, Jenkins, and RabbitMQ. Spryker or your own identity provider (IdP) manages the user.
- **IAM user:** An AWS Identity and Access Management (IAM) user signs in to the AWS Management Console and AWS CLI. This covers VPN and legacy SSH access. IAM access is being phased out in favor of SSO. Once your project is onboarded to SSO, use your SSO user instead.

You create and manage IAM users and Spryker-managed SSO users in CloudHub. Users who sign in through your own IdP are managed in your IdP. For details, see [User management (SSO)](/docs/ca/dev/cloud-hub/sso-user-management.html) and [User management (IAM)](/docs/ca/dev/cloud-hub/user-management.html).

## SSO access

- [SSO access](/docs/ca/dev/access/sso-access.html): what SSO is and how to sign in to each service.
- [Choose an identity provider for SSO](/docs/ca/dev/access/sso-choose-an-identity-provider.html): compare Spryker-managed users with your own IdP.
- [Integrate your identity provider with Spryker SSO](/docs/ca/dev/access/sso-idp-integration-process.html): connect your corporate IdP using OIDC or SAML 2.0.
- [SSO security options](/docs/ca/dev/access/sso-security-options.html): set up passkeys and passwordless sign-in.
- [Connect to AWS CLI with an SSO user](/docs/ca/dev/access/connecting-to-aws-cli-with-an-sso-user.html): get temporary AWS CLI credentials with SAML2AWS.
- [Manage SSO users](/docs/ca/dev/cloud-hub/sso-user-management.html): instruction on how to manage SSO users.

## IAM access

- [Connect to AWS Console and CLI with an IAM user](/docs/ca/dev/access/connecting-to-aws-console-and-cli-with-an-iam-user.html): sign in with MFA and configure AWS CLI access.
- [Connect to services via SSH](/docs/ca/dev/access/connect-to-services-via-ssh.html): connect to internal services through the bastion host. SSH access is only available with traditional, IAM-based access.
- [Manage IAM users](/docs/ca/dev/cloud-hub/user-management.html): instruction on how to manage IAM users.

## Access for all users

- [AWS permissions](/docs/ca/dev/access/aws-permissions.html): what every user can do in AWS, regardless of the access method.

