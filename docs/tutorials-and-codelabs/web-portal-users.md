---
title: Codelab · Set Up Web Portal Users
description: Create Portal users that exist in Keycloak and as FHIR Practitioners, assign them to an organisation, a location and a care team, then edit one and deactivate another.
slug: /tutorials-and-codelabs/web-portal-users/
sidebar_label: Set Up Users
sidebar_position: 40
guide_type: Codelab
guide_status: ready
guide_focus: Understand what a Portal user is across Keycloak and FHIR
repository: web-portal
---

## Step 1 · Before you begin

### What you will build

Two health worker accounts. Each one is a Keycloak user that can sign in, a FHIR Practitioner the Portal lists, a PractitionerRole that records the job and the place, and a place on a care team. You create one with the quick form and one with the guided wizard, follow both into Keycloak and FHIR, then edit one and deactivate the other.

### What you will learn

- What a user is in the Portal, across Keycloak and FHIR
- Which part the gateway writes and which part the Portal writes as a FHIR transaction
- The two ways to add a user, and when each one fits
- What editing and deactivating change, and what they leave alone

### What you will need

- The reference environment from [set up the environment](/components/reference-infrastructure/), with the Portal open at `http://localhost:8084`. Creating a user posts to `/api/users`, which the Reference Backend serves from inside the gateway, and the reference environment runs it.
- An administrator account in that environment, such as `admin-user`. [Run the Web Portal](/components/web-portal/run/) lists the sample accounts.
- Basic knowledge of the FHIR [Practitioner](https://hl7.org/fhir/R4/practitioner.html) and [PractitionerRole](https://hl7.org/fhir/R4/practitionerrole.html) resources

## Step 2 · Read the Users screen

1. Sign in as `admin-user` and select **Users** in the sidebar.

   The page reads "Search and manage practitioner accounts." The table lists the practitioners from the sample data.

2. Type part of a practitioner's name in the search box. The table narrows to the matches. Clear the search.

3. Open the **Status** filter and choose **Inactive**. If nobody is inactive yet, the table reads "No practitioners match the current filters." Select **Clear all**.

4. Open the row menu at the end of any row and select **View details**. A drawer shows the practitioner's Basic Information, Role and Status, Primary Organisation, Location and Care Teams. Close it.

The table reads FHIR Practitioner resources. The drawer reads the gateway's practitioner details endpoint, and falls back to the Practitioner itself when the person holds no role yet.

## Step 3 · Create a user with the quick form

1. Select **Add user**, then choose **Quick add**. Every field is on one screen.

2. Fill in Basic Information with a given name of `Amina`, a family name of `Wanjiru`, and an email address of `amina.wanjiru@example.org`. Add a phone number, gender and date of birth if you like.

   The part of the email address before the `@` becomes the Keycloak username, and it must be at least three characters long. `amina.wanjiru` qualifies.

3. Under Role and Status, choose **Nurse** and keep the status active.

   These roles describe the person's job, from the FHIR practitioner role codes, and are stored on the PractitionerRole. The roles that decide which Portal screens a person reaches are Keycloak realm roles, and you manage those in Keycloak.

4. Choose an organisation, a location and a care team from the sample data.

5. Select **Save**. The message "User created" appears, the drawer closes, and Amina Wanjiru is in the table with Nurse and the organisation you chose.

Three things happened, in this order.

1. The Portal sent the name, email and other details to `POST /api/users`. The gateway created the Keycloak account and the FHIR Practitioner, and returned the Practitioner with the Keycloak user id as an identifier.
2. The Portal posted one transaction Bundle with a PractitionerRole for the organisation and location, carrying the role code, and an update that adds the practitioner to the care team.
3. The Portal wrote an AuditEvent for the new user.

If the first call succeeds and the second fails, you see "User created, but role/team assignment failed. Edit the user to retry."

## Step 4 · Follow the user into Keycloak and FHIR

1. Open the Keycloak administration console with the credentials that `./dev.sh up` printed, switch to the Portal's realm, and open **Users**. `amina.wanjiru` is listed and enabled. Passwords, required actions and realm roles are set here, not in the Portal.

2. In the Portal, open **FHIR Viewer**, choose Practitioner, and search by name for `Wanjiru`. Open the result. Its `identifier` carries the Keycloak user id and `active` is `true`.

3. Choose PractitionerRole and open the one whose `practitioner` points at Amina. Its `organization`, `location` and `code` match what you chose.

4. Choose CareTeam and open the team you chose. Its `participant` list includes Amina's Practitioner.

5. Open **Audit log**. The newest event records the creation, with `admin-user` as the agent.

**Checkpoint.** One Keycloak account, one Practitioner, one PractitionerRole and one care team update.

## Step 5 · Create a user with the guided wizard

1. Select **Add user**, then choose **Guided wizard**. A stepper titled Onboarding progress walks through Basic information, Role and status, Organisation, Location, Care teams and Review.

2. Enter a given name of `Daniel`, a family name of `Omondi` and an email address of `daniel.omondi@example.org`, then select **Next**. Try selecting **Next** with the email address empty first. The field reads "Email address is required." and the wizard stays on the step.

3. Choose **Doctor**, then an organisation, a location and a care team, selecting **Next** after each step.

4. On Review, check the summary and select **Create user**. The message "User created" appears.

The two forms send the same request and the same Bundle. The wizard suits someone who does not know the assignments yet. The quick form suits someone who does.

## Step 6 · Edit a user

1. Open Amina's row menu and select **Edit Details**.

2. Choose a different location, add a second care team, and select **Save**.

   The Portal sends the changed details to `PUT /api/users/{id}`, keeping the original username so the Keycloak account is not renamed. It then sends one Bundle that deletes Amina's PractitionerRoles, creates fresh ones from the form, and updates her care team memberships. The gateway writes the Practitioner. The Bundle never does.

3. Open **View details**. The location and both care teams show the change.

## Step 7 · Deactivate a user

1. Open Daniel's row menu and select **Deactivate user**. The dialog asks "This user will no longer be able to sign in. Continue?" Select **Deactivate**.

2. The message "User deactivated" appears, and Daniel's status is Inactive.

3. Open **Audit log**. The newest event records the deactivation, with the number of roles that ended and care team memberships that were removed.

The Portal sends one FHIR Bundle. It sets the Practitioner's `active` to `false`, gives each of Daniel's PractitionerRoles an end date, and removes him from his care teams. Nothing is deleted, so his history stays intact. This Bundle does not call the gateway's user endpoint, so check his Keycloak account in the console and disable it there when sign-in must stop at once.

## Troubleshooting

### Creating a user fails

The gateway is not running, or the account lacks the permission to create users. [Run the Web Portal](/components/web-portal/run/) covers both.

### The email address is rejected as a username

The part before the `@` becomes the Keycloak username, and it needs at least three characters.

### The new user cannot sign in

The Portal does not set a password. Set one in the Keycloak console, and give the account the realm roles it needs.

## Congratulations

You created users two ways, followed them through Keycloak and FHIR, and edited and deactivated them.

### What we have covered

- A Portal user as a Keycloak account plus Practitioner, PractitionerRole and care team resources
- The gateway writing the account and the Practitioner, and the Portal writing the assignments in one Bundle
- The quick form and the guided wizard
- Editing as a replacement of roles, and deactivating by ending roles rather than deleting

### Next steps

- [Who can reach what](/configure/web-portal-access/) for the realm roles behind each screen
- [Run the Client App](/components/client-app/run/) and sign in as a health worker you created
