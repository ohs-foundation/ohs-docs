---
title: Codelab · Set Up a Deployment with the Setup Wizard
description: Draft a location hierarchy, an organisation and a care team in the Portal's Setup Wizard, review the plan, and commit it to the FHIR server in one transaction.
slug: /tutorials-and-codelabs/web-portal-setup-wizard/
sidebar_label: Setup Wizard
sidebar_position: 30
guide_type: Codelab
guide_status: ready
guide_focus: Build the structure a new deployment needs in one guided pass
repository: web-portal
---

## Step 1 · Before you begin

### What you will build

The structure for a fictional county. You create two locations linked as parent and child, an organisation that manages the lower location, and a care team that belongs to the organisation. The wizard keeps everything as a draft in your browser tab until you commit it.

### What you will learn

- When the wizard opens on its own, and how to open it yourself
- How each step becomes a FHIR resource and how the steps reference each other
- How draft resources point at each other before they have ids
- What the review step shows, and what commits in one transaction

### What you will need

- The development setup from [Run the Web Portal from source](/tutorials-and-codelabs/web-portal-run-from-source/), signed in as `admin-user`. The wizard needs the `setupWizard` flag and the `setup.view` permission, which the reference document gives to `admin` only.
- Basic knowledge of the FHIR [Location](https://hl7.org/fhir/R4/location.html), [Organization](https://hl7.org/fhir/R4/organization.html) and [CareTeam](https://hl7.org/fhir/R4/careteam.html) resources

The wizard can also queue users, which it creates after the structure through the gateway's user endpoint. This codelab leaves that step empty, because the development setup's gateway does not serve that endpoint. [Set up Web Portal users](/tutorials-and-codelabs/web-portal-users/) covers creating users.

## Step 2 · Open the wizard

1. Select **Setup Wizard** in the sidebar.

   The page reads "Create locations, organisations, care teams, and users for a fresh deployment." Below it, "Draft saved in this browser tab." A stepper shows Locations, Organisations, Care teams, Users and Review.

2. If a draft from an earlier attempt is showing, select **Reset draft**.

On a new instance, one with no locations and no organisations on the server, the Portal opens the wizard for an administrator straight after sign-in, once per browser tab. With the sample data loaded you open it yourself. Either way the wizard adds to what is already on the server.

## Step 3 · Draft the locations

Locations form a tree through `partOf`. A draft location can point at another draft location or at one already on the server.

1. In the Locations step, enter `Acme County` as the name, leave the parent at **(root)**, and keep the status active.

2. Select **Add location to draft**. The draft list shows Acme County with a draft badge.

3. Enter `Acme Sub County` as the name and choose Acme County as its parent. The parent list offers the server's locations and the draft ones, and marks the draft ones.

4. Select **Add location to draft**, then **Next**.

**Checkpoint.** The stepper marks Locations as done. The draft lives in the tab's session storage, so reloading the tab keeps it and a new tab starts empty.

## Step 4 · Draft an organisation

An organisation manages locations. The wizard records that on each location you link, in its `managingOrganization`.

1. In the Organisations step, enter `Acme Health Centre` as the organisation name, keep the status active, and link the Acme Sub County location.

2. Select **Add organisation to draft**. The list shows Acme Health Centre with one managed location.

3. Select **Next**.

If **Next** refuses with "Add at least one item before continuing.", the draft list is empty. Add the organisation first.

## Step 5 · Draft a care team

A care team belongs to an organisation. This step only offers organisations from the current draft.

1. In the Care teams step, enter `Acme Outreach Team` as the care team name and choose Acme Health Centre.

2. Select **Add care team to draft**, then **Next**.

## Step 6 · Skip the users step

The Users step queues people to create after the structure is committed. Leave it empty and select **Next**.

## Step 7 · Review and commit

1. Read the summary at the top of the Review step. It counts 2 locations, 1 organisation, 1 care team and 0 users. Each section below lists the planned resources, with an **Edit step** button that takes you back to that step with the draft intact.

2. Select **Commit setup**.

   The status reads "Creating structure…" and then "Setup committed". The wizard sends one transaction Bundle with the four resources. The temporary references between draft resources are replaced with the ids the server assigns, so the parent link, the managed location and the care team's organisation all resolve.

3. Open **Locations**. Acme County is a new root beside the sample hierarchy, with Acme Sub County under it. Select Acme Sub County, and its detail panel shows Acme Health Centre under Managing Organisation.

4. Open **Care Teams**. Acme Outreach Team is listed with Acme Health Centre as its organisation.

5. Confirm on the server.

```shell
curl -s 'http://localhost:8080/fhir/Location?name=Acme&_elements=name,partOf,managingOrganization'
```

   You see two locations. The sub-county's `partOf` references the county, and its `managingOrganization` references the new organisation.

**Checkpoint.** The dashboard totals rise by two locations, one organisation and one care team.

## Step 8 · See what one transaction protects

1. Open **Setup Wizard** again. The draft is empty after a successful commit.

2. Add a location named `Acme Clinic` under Acme County, select **Next** until you reach Review, and select **Commit setup**.

Because the structure goes to the server as one Bundle, either every resource is created or none is. If the server rejects one entry, nothing is written and the wizard keeps the draft, so you can correct it and commit again.

## Troubleshooting

### Setup Wizard is not in the sidebar

You are signed in as `manager-user`, or the `setupWizard` flag is off. Sign in as `admin-user`, and check `VITE_FLAG_SETUP_WIZARD` in `.env` and `flags` in the configuration document.

### The draft disappeared

Drafts live in one tab's session storage. Closing the tab, or opening the wizard in another tab, starts with an empty draft.

### Queued users all failed

The gateway in use does not serve the user endpoint. The structure was still committed. Remove the users from the draft, or run against the reference environment and select **Retry failed users**.

## Congratulations

You built a deployment's structure in the Portal and committed it to the FHIR server in one transaction.

### What we have covered

- Opening the wizard yourself, and when it opens on its own
- Locations linked by `partOf`, an organisation that manages one, and a care team under it
- Draft references and how they become server ids on commit
- The review step and the single transaction behind Commit setup

### Next steps

- [Set up Web Portal users](/tutorials-and-codelabs/web-portal-users/) to add the people who work in this structure
- [Run the Client App](/components/client-app/run/) to see how a health worker's data follows their assigned location
