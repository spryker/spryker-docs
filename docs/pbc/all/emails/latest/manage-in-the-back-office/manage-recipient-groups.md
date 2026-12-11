---
title: Manage recipient groups
description: Learn how to create, edit, and delete recipient groups that receive a blind copy of automated emails in the Back Office.
last_updated: Dec 10, 2026
template: back-office-user-guide-template
label: early-access
related:
  - title: Email Template Management feature overview
    link: docs/pbc/all/emails/latest/email-template-management-feature-overview.html
  - title: Edit email templates
    link: docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html
---

This document describes how to manage recipient groups in the Back Office. A *recipient group* is a named list of internal email addresses, such as your customer service team. When you assign a group to an [automated email](/docs/pbc/all/emails/latest/email-template-management-feature-overview.html), every address in the group receives a blind copy (BCC) of each email of that type that is sent. Because a group is maintained in one place, you change the team once, and every email that uses the group follows.

## Prerequisites

To start working with recipient groups, go to **Emails&nbsp;<span aria-label="and then">></span> Recipient groups**.

Review the [reference information](#reference-information-manage-recipient-groups) before you start, or look up the necessary information as you go through the process.

## Create a recipient group

1. On the **Recipient groups** page, click **Create group**.
2. On the **Create recipient group** page, enter a **Group name**.
3. For **Email addresses (one per line)**, enter the addresses of the group, each on its own line.
4. Click **Save**.
    This opens the **Recipient groups** page with the message `The recipient group was saved.` displayed. The group is displayed in the list.

A new group does not receive copies until you assign it to an email. To assign it, see [Send copies to recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#send-copies-to-recipient-groups).

## Edit a recipient group

1. On the **Recipient groups** page, click **Edit** next to the group you want to edit.
2. On the **Edit recipient group** page, update the **Group name**.
3. For **Email addresses (one per line)**, add or remove addresses.
4. Click **Save**.
    This opens the **Recipient groups** page with the message `The recipient group was saved.` displayed.

The change applies to every email in **Used by** from the next email sent. To open one of these emails, click its name.

## Delete a recipient group

1. On the **Recipient groups** page, click **Edit** next to the group you want to delete.
2. On the **Edit recipient group** page, check **Used by** for the emails that send a copy to this group.
3. Click **Delete group**.
    The group is deleted without a confirmation. This opens the **Recipient groups** page with the message `The recipient group was deleted. Mail types that used it now send without this BCC.` displayed.

To stop one email from sending copies to a group without deleting the group, remove the group on that email's **Settings** tab instead. For details, see [Send copies to recipient groups](/docs/pbc/all/emails/latest/manage-in-the-back-office/edit-email-templates.html#send-copies-to-recipient-groups).

## Reference information: Manage recipient groups

![The Recipient groups page in the Back Office, listing two groups with their number of addresses and the emails that use them](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/emails/latest/manage-in-the-back-office/manage-recipient-groups/recipient-groups.png)

The following table describes the columns of the **Recipient groups** table. You can search and sort the table by **Name**.

| COLUMN | DESCRIPTION |
| --- | --- |
| **Name** | Name of the group. |
| **Addresses** | Number of addresses in the group. |
| **Used by** | Emails that send a copy to the group. Each name opens the email's page. |
| **Last changed** | Date of the last change to the group. |
| **Actions** | **Edit** opens the group. |

The following table describes the attributes you enter when creating and editing a recipient group:

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| **Group name** | Unique name of the group. It is displayed on the **Settings** tab of every email and in the summary line of the emails that use the group. |
| **Email addresses (one per line)** | Addresses that receive the copies, one per line. Each line must be a valid email address. Empty lines are ignored. |
| **Used by** | Displayed on the **Edit recipient group** page only. Emails that send a copy to the group. If no email uses the group, `No email sends a copy to this group yet.` is displayed. |

**Tips and tricks**

- An address that already receives the email, as the recipient or through another group, gets one copy only.
- Test sends from the **Preview and test send** page and the visual builder do not go to recipient groups. Only emails that are actually sent do.
- If sending of an email is deactivated, its recipient groups do not receive copies either.

If the save fails, the page shows one of the following errors:

| ERROR | CAUSE |
| --- | --- |
| `A recipient group named "{name}" already exists.` | Another group has the same name. Enter a different name. |
| `"{address}" is not a valid email address.` | A line is not a valid email address. Fix or remove the line. |
| `A recipient group needs at least one email address.` | **Email addresses (one per line)** is empty. |
