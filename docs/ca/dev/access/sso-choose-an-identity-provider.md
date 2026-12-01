---
title: Choose an identity provider for SSO
description: Compare Spryker-managed SSO users with your own identity provider to decide how your team signs in to Spryker Cloud services.
template: concept-topic-template
last_updated: Dec 1, 2026
related:
  - title: Integrate your identity provider with Spryker SSO
    link: docs/ca/dev/access/sso-idp-integration-process.html
  - title: User management (SSO)
    link: docs/ca/dev/cloud-hub/sso-user-management.html
---

{% info_block infoBox %}

This feature is part of a gradual rollout and will be available to everyone eventually. We will notify your team once your project is onboarded. SSO replaces [IAM access](/docs/ca/dev/access/iam-access.html), which is being phased out, so all projects move to SSO.

{% endinfo_block %}

With [SSO access](/docs/ca/dev/access/sso-access.html), your team signs in once to the AWS Management Console, AWS CLI, VPN, Jenkins, and RabbitMQ. Spryker's login service, Keycloak, handles the sign-in. Before you start using SSO, decide which identity provider (IdP) manages your users and verifies who they are:

- **Spryker IdP:** Spryker manages your users in Keycloak. You create users and assign their permissions in CloudHub.
- **Your own IdP:** Keycloak forwards the sign-in to your corporate IdP, such as Microsoft Entra ID, Okta, or Google Workspace. Your IdP verifies the user, and groups in your IdP define which services the user can access.

## Compare the options

<div class="width-100">

| | Spryker IdP | Your own IdP |
| --- | --- | --- |
| Setup | No setup is needed. You can create users as soon as SSO is enabled for your project. | One-time [integration with Spryker support](/docs/ca/dev/access/sso-idp-integration-process.html) using OpenID Connect (OIDC) or SAML 2.0. You configure an application in your IdP, test it, and agree on a go-live date with us. |
| Create and remove users | In [User management (SSO)](/docs/ca/dev/cloud-hub/sso-user-management.html) in CloudHub. | In your IdP. You cannot create or manage these users in CloudHub. |
| Assign service permissions | Per user, service, and environment in CloudHub. | Through group membership in your IdP. Spryker maps your groups to service roles. |
| Credentials | Users set a separate Spryker SSO password through a link sent by email. | Users sign in with their corporate credentials. Spryker does not store or process their passwords. |
| Authentication options | Two-factor authentication with TOTP/HOTP or recovery codes, passkeys, and passwordless sign-in. For details, see [SSO security options](/docs/ca/dev/access/sso-security-options.html). | The policies of your IdP, such as MFA, passkeys, passwordless sign-in, conditional access, and device or network rules, if your IdP supports them. The passkeys and passwordless sign-in that Keycloak provides are not available. |
| Offboarding | Delete the user in CloudHub. | Disable the user in your IdP, or remove the user from a group. Group changes apply at the user's next sign-in if the group mapper uses the force synchronization mode. |
| Maintenance | None. | Renew the client secret or signing certificate before it expires. Otherwise, sign-in stops. |

</div>

## When to choose the Spryker IdP

- You do not have a corporate IdP, or your IdP supports neither OIDC nor SAML 2.0.
- You want to start using SSO without an integration project.
- Only a few people need access, so managing each user in CloudHub is practical.
- You want to use passkeys or passwordless sign-in, and your IdP does not provide them.

## When to choose your own IdP

- Your security policy requires corporate credentials, your own MFA, or conditional access for all systems.
- You want to handle joiners and leavers in one place, so that access to Spryker services is granted and removed through IdP groups.
- Many people need access across several environments, and managing each user in CloudHub takes too much effort.
- You need sign-in logs in your IdP for audits and compliance.

## Use both options

Your own IdP can replace Spryker-managed users or work alongside them. When users enter an email address on a domain that is linked to your IdP, Keycloak redirects them to your IdP. Spryker-managed users whose email addresses are on other domains keep signing in with their Spryker SSO credentials.

Each user can exist in only one place. Managing the same user both in CloudHub and in your IdP is not supported. Spryker-managed users with an email address on a linked domain are also redirected to your IdP, so manage these users only in your IdP.
