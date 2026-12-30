---
title: Update variables in the Parameter Store
description: Learn how to change the value of an existing environment variable in the AWS Parameter Store, apply it to your Spryker Cloud environment, and roll it back.
last_updated: Dec 28, 2026
template: howto-guide-template
keywords: environment variable management, secret rotation, credential rotation
---

This document describes how to change the value of an existing variable in the Parameter Store and apply the change to a running environment. Use it, for example, to rotate the API key of a third-party service.

To create a variable, see [Add variables in the Parameter Store](/docs/ca/dev/add-variables-in-the-parameter-store.html).

## Prerequisites

- You have access to the AWS account of the environment you want to update. By default, each environment has a separate AWS account.
- The variable is customer-owned and has `public` in its path, for example, `/fashion_club_store/staging/secret/app/public/mail_token`. You cannot update Spryker-owned variables or variables with `limited` in their path. To request a change to these variables, create a request in the [Support Portal](https://portal.spryker.com/).

If you are rotating a credential of a third-party service, create the new credential in that service first. Keep the old credential active until you have verified the new one, so that the integration keeps working during the update.

## Update the value of a variable

1. Sign in to the AWS Management Console with the AWS account of the environment you want to update, and select the region of the environment.
2. Go to **Services** > **Parameter Store**.
3. In the **My parameters** pane, click the name of the variable you want to update.
4. Check that the project and environment in the variable path are correct.
5. Click **Edit**.
6. In **Value**, replace the current value with the new one.
    Make sure that the value has no leading or trailing spaces or line breaks.
7. Click **Save changes**.
8. Click the name of the variable again, and on the **Overview** tab, check that the version number has increased by one.
9. To check the value of a secret, click **Show** under the masked value.

![The masked value of a secret in the Parameter Store with the Show link under it](https://spryker.s3.eu-central-1.amazonaws.com/docs/cloud/spryker-cloud-commerce-os/parameter-store/aws-parameter-store-show-secret.png)

The new value is now stored, but your environment still uses the old one. To start using the new value, apply the change.

To update the variable in another environment, such as production, repeat the procedure in the AWS account of that environment.

## Apply the change to your environment

Running containers do not pick up changes from the Parameter Store automatically. The pipeline you need to run depends on the bucket, which is the part of the variable path after `config` or `secret`:

| BUCKET | USED BY | PIPELINE |
|---|---|---|
| `app` | Application services | `ECS-updater-{project}-{environment}` |
| `scheduler` | Scheduler | `Rollout_Scheduler_{project}-{environment}` |
| `common` | All resource types | `NORMAL_Deploy_Spryker_{project}-{environment}` |

{% info_block warningBox "Full deployment" %}

`NORMAL_Deploy_Spryker_{project}-{environment}` runs a full deployment. It deploys the application version set in the `desired_version` parameter or, if this parameter is set to `latest`, the head of the connected branch. Before you run the pipeline, check the value of `desired_version` and make sure that the code it deploys is ready to be released. For more information about application versions, see Deploy in a production environment.

{% endinfo_block %}

To run the pipeline, do the following:

1. In the AWS account of the same environment, go to **Services** > **CodePipeline**.
2. On the **Pipelines** page, select the pipeline from the preceding table.
3. Click **Release change**.
4. In the **Release change** window, click **Release**.
5. If you are running `NORMAL_Deploy_Spryker_{project}-{environment}`, approve the deployment:
   1. In the **Please_approve** stage, click **Review**.
   2. Review the details and click **Approve**.

The deployment does not continue until you approve it. For details, see [Run a deployment pipeline](/docs/ca/dev/deploy-in-a-production-environment.html#run-a-deployment-pipeline).

![The Pipelines page in AWS CodePipeline with the Release change button above the list of pipelines](https://spryker.s3.eu-central-1.amazonaws.com/docs/cloud/spryker-cloud-commerce-os/parameter-store/aws-codepipeline-pipelines-list.png)

When the **Latest execution status** of the pipeline is **Succeeded**, your environment uses the new value.

## Verify the change

1. Test the functionality that uses the variable. For example, if you updated the API key of a payment provider, place a test order in your staging environment.
2. Check the application logs for authentication or connection errors.
3. If you rotated a credential, revoke the old one in the third-party service.

## Roll back the change

The Parameter Store keeps the previous versions of a variable, so you can restore an earlier value:

1. In the Parameter Store, click the name of the variable.
2. On the **History** tab, find the version with the value you want to restore and copy the value.
3. [Update the variable](#update-the-value-of-a-variable) with the copied value.
4. [Apply the change](#apply-the-change-to-your-environment).

If you have already revoked the old credential in the third-party service, restoring its value does not restore access. In this case, create another credential and update the variable with it.

## Additional resources

- [Working with parameter versions in Parameter Store](https://docs.aws.amazon.com/systems-manager/latest/userguide/sysman-paramstore-versions.html)
- [Start a pipeline manually](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-rerun-manually.html)

The images on this page are from the [AWS Systems Manager User Guide](https://docs.aws.amazon.com/systems-manager/latest/userguide/parameter-create-console.html) and the [AWS CodePipeline User Guide](https://docs.aws.amazon.com/codepipeline/latest/userguide/pipelines-view-console.html), © Amazon Web Services, Inc., used unmodified under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
