---
title: Codelab · Configure the Web Portal Without a Rebuild
description: Change the Portal's name, colours, sidebar, feature flags, permissions, copy and dashboard by editing one JSON document and reloading the browser.
slug: /tutorials-and-codelabs/web-portal-configure/
sidebar_label: Configure Without a Rebuild
sidebar_position: 20
guide_type: Codelab
guide_status: ready
guide_focus: Make the Portal your own deployment's without touching its code
repository: web-portal
---

## Step 1 · Before you begin

### What you will build

A configuration document for a fictional deployment called Acme Health. It gives the Portal its own name and colours, a reordered sidebar, one feature switched off, one permission widened, renamed copy, a British locale and a curated dashboard. You also break the document on purpose and watch the Portal fall back.

### What you will learn

- Where the configuration document lives and when the Portal reads it
- Which value wins when the document and the build settings disagree
- How flags, permissions and the sidebar gate each screen
- How copy is renamed one message key at a time
- What happens when the document is invalid, and how `pnpm config:check` reports it

### What you will need

- The development setup from [Run the Web Portal from source](/tutorials-and-codelabs/web-portal-run-from-source/), with `pnpm dev` running and `admin-user` signed in
- A text editor. One that reads JSON Schema completes field names as you type, because the document's `$schema` key points at `portal-config.schema.json` beside it.

Every step edits `apps/ohs-player-web/public/portal-config.json`. The development server serves it fresh on every page load, so the loop is edit, save and reload. [Configure the Web Portal](/configure/web-portal-configuration/) is the reference for each field.

## Step 2 · Read the document

1. Open `apps/ohs-player-web/public/portal-config.json`.

   The checked-in document sets `product`, `brand`, `navigation`, `permissionMap`, `locale` and `customEndpoints`. Every field is optional.

2. Learn the order in which a value is chosen. For each field, the Portal takes the first of these that sets it.

   1. The document as fetched on this page load
   2. The last valid document this browser loaded, used only when the fetch fails or the document is invalid
   3. The `VITE_` value from `.env`, baked in at build time
   4. The default in the application's source

   Maps such as `flags`, `permissionMap`, `messages` and the brand colours combine key by key, so the document can change one flag and leave the rest alone. The `navigation` list and a `dashboard.layout` replace the default as a whole, because their order matters.

3. Check the document before you change it.

```shell
pnpm config:check
```

   The command reports the document as valid. `pnpm build` runs the same check, so an invalid document cannot ship in an image.

## Step 3 · Rename the product

1. Change the product name.

```json
"product": { "name": "Acme Health" }
```

2. Save and reload. The top bar reads Acme Health. Sign out and the sign-in page shows Acme Health beside the logo as well. Sign back in.

The logo and favicon are files in `apps/ohs-player-web/public/`, not fields in the document.

## Step 4 · Pin the brand colours

`brand.overrides` pins colour roles in the light scheme and `brand.darkOverrides` pins them in the dark scheme. A role you do not pin keeps the colour generated from the palette. Each pin becomes a CSS variable, so `primary` becomes `--ohs-sys-color-primary`.

1. Replace the `brand` field with a purple set.

```json
"brand": {
  "overrides": {
    "primary": "#7C3AED",
    "on-primary": "#FAFAFA",
    "primary-container": "#EDE9FE",
    "secondary-container": "#EDE9FE"
  },
  "darkOverrides": {
    "primary": "#C4B5FD",
    "primary-container": "#3B1D7A",
    "secondary-container": "#3B1D7A"
  }
}
```

2. Save and reload. The active sidebar row, the primary buttons and the dashboard badges turn purple. Switch between the light and dark schemes with the sun and moon button in the top bar. Both follow the pins.

The active sidebar row draws `primary` text on a `secondary-container` fill, so pin the two together and keep their contrast at 4.5 to 1 or more. Run `pnpm contrast:check` to test the pairs the Portal relies on.

## Step 5 · Reorder and trim the sidebar

`navigation` lists the Portal's own screens. It replaces the built-in list as a whole, and entries are sorted by `order`.

1. In the `navigation` array, give `users` an `order` of `10` and `dashboard` an `order` of `20`. Save and reload. Users is now first.

2. Remove the `fhirViewer` entry. Save and reload. FHIR Viewer leaves the sidebar.

3. Open `http://localhost:5173/resources` by hand. The screen still opens, because removing a sidebar entry hides the link, not the screen. The next step switches the feature off properly.

An entry's `id` must name one of the Portal's screens, its `to` must start with `/`, and it needs an `order`. Entries added by extensions are not listed here. Each extension positions its own entry with the `order` in its manifest.

## Step 6 · Switch a feature off

`flags` overrides the `VITE_FLAG_` values from `.env`. The reference application accepts eight names, `userMgmt`, `locationMgmt`, `careTeams`, `dashboard`, `orgMgmt`, `setupWizard`, `fhirViewer` and `auditLog`.

1. Add a `flags` field.

```json
"flags": { "fhirViewer": false }
```

2. Save and reload, then open `http://localhost:5173/resources` again. You see the same Page not found screen as any address the Portal does not serve. The flag is checked before sign-in, so a signed-out visitor sees the same screen.

3. Put the `fhirViewer` sidebar entry back, set the flag to `true`, save and reload. FHIR Viewer returns.

A flag name the application does not know makes the document invalid until the name is added to the application's `FLAG_NAMES`.

## Step 7 · Widen a permission

Every gated screen, sidebar entry and dashboard card names a permission, and `permissionMap` says which roles hold it. Roles come from the `roles` claim in the Keycloak token.

1. In `permissionMap`, let care team managers read the audit log.

```json
"audit.view": ["admin", "care-team-manager"]
```

2. Save, sign out, and sign in as `manager-user` with the password `manager`. Audit log is now in the sidebar and opens. Setup Wizard stays hidden, because `setup.view` still lists only `admin`.

3. Sign out and sign back in as `admin-user`.

A key in the document replaces that one permission and leaves the rest of the map alone.

## Step 8 · Rename copy and set the locale

`messages` overrides any message by its key, and `locale` sets how dates and numbers are formatted. Each label has its own key, so a rename is made key by key.

1. Add `messages` and change `locale`.

```json
"messages": {
  "navUsers": "Staff",
  "pageUsers": "Staff",
  "pageUsersDescription": "Search and manage staff accounts.",
  "kpiTotalUsers": "Total Staff",
  "recentUsersTitle": "Recently Added Staff",
  "recentUsersSubtitle": "Most recently created or updated staff.",
  "distributionUsers": "Staff Distribution",
  "resourceTypePractitioner": "Staff member"
},
"locale": "en-GB"
```

2. Save and reload. The sidebar, the page heading and the three dashboard cards all say Staff. Dates in the audit log use the British format.

3. Misspell a key on purpose. Change `navUsers` to `navUser`, save and reload. A warning names the key and suggests `navUsers`, and the rest of the document still applies. Fix the key.

The shell declares its keys in `packages/ohs-player-web-shell/src/i18n/shellMessages.ts` and the reference application declares its page headings in `apps/ohs-player-web/src/i18n/appMessages.ts`. Search those two files for a word to find every key that carries it. `locale` does not translate anything. Supply translated `messages` for another language.

## Step 9 · Curate the dashboard

Without a `dashboard` field, the dashboard shows each built-in card whose screen the user can open, with at most four totals in the top row. The field sets what every user starts from.

1. Add a `dashboard` field.

```json
"dashboard": {
  "layout": {
    "kpi": ["kpi.users", "kpi.locations"],
    "main": ["recent.users"],
    "side": ["chart.usersByStatus"]
  },
  "available": ["kpi.*", "recent.*", "chart.*"],
  "userCustomization": true
}
```

2. Save and reload. The top row shows two totals. Below it, the recently added staff table sits beside the staff distribution chart.

3. Select **Configure dashboard**, then **Add widget**. The list offers the other built-in cards, because `available` allows them. Cancel without saving.

4. Set `"userCustomization": false`, save and reload. Configure dashboard is gone, and every user sees the deployment's layout.

5. Change `"recent.users"` to `"recent.visits"`, save and reload. In development the page stays blank and the browser console reports that `dashboard.layout.main[0]` is not a dashboard widget, followed by the ids it knows. In a production build the same message goes to the error callback and the rest of the dashboard renders. Change the id back.

The built-in ids are `kpi.`, `recent.` and `chart.` followed by the screen, such as `kpi.users` or `chart.usersByStatus`. An extension widget joins the same list under its manifest id, such as `schedules.active`.

## Step 10 · Break the document and watch the fallback

1. Set `"order": "ten"` on the `users` sidebar entry. Save and reload.

   The Portal still starts. It uses the last valid document this browser loaded, which it keeps in local storage under `ohs-portal-config`. In development an error message names the field and the type it expected.

2. Run the check.

```shell
pnpm config:check
```

   The terminal shows the same field and message, and the command exits with an error. This is the check that stops `pnpm build`.

3. Set the value back to `10` and run `pnpm config:check` again. The document is valid.

## Congratulations

You reconfigured a running Portal for a new deployment without changing its code or rebuilding it.

### What we have covered

- The configuration document, its fields and the order in which a value is chosen
- Brand colours in the light and dark schemes
- The sidebar, feature flags and the permission map
- Renaming copy key by key, and setting a locale
- A curated dashboard that users may or may not change
- The fallback on an invalid document, and `pnpm config:check`

### Next steps

- [Write a Web Portal extension](/tutorials-and-codelabs/web-portal-extension/) to add screens and cards the document cannot express
- [Configure the Web Portal](/configure/web-portal-configuration/) for every field and its fallback
- [Who can reach what](/configure/web-portal-access/) for every permission and the roles that hold it
