---
title: Codelab · Write a Web Portal Extension
description: Add a list page, a detail page, a sidebar entry, three dashboard widgets, a row action and a form to the Portal from one folder and one manifest, then see what the host checks at startup.
slug: /tutorials-and-codelabs/web-portal-extension/
sidebar_label: Write an Extension
sidebar_position: 50
guide_type: Codelab
guide_status: ready
guide_focus: Add screens and cards to the Portal without changing the shell
repository: web-portal
---

## Step 1 · Before you begin

### What you will build

A `practice` extension for the Portal's example application. It reads the sample practitioners, so it needs no new data, and it uses every place the shell lets an extension plug in. Everything lives in one folder, with a manifest that declares it, and installing it is one line.

### What you will learn

- When an extension is the right way to change the Portal
- The shape of an extension manifest
- How pages, sidebar entries and widgets are gated by a flag, the session and a permission
- How a slot lets an extension add an action to an existing screen
- What the host checks at startup, and what a failure looks like in development and in production
- How to test a manifest against the shell's rules

### What you will need

- The development setup from [Run the Web Portal from source](/tutorials-and-codelabs/web-portal-run-from-source/), with the backing services running and the sample data loaded
- The reference application stopped, because the example application uses the same fixed port
- A code editor with TypeScript support, so a wrong region or slot shows as an error before you run anything
- Basic knowledge of React and TypeScript

[Extend the Web Portal](/extend/web-portal-extensions/) explains when to configure, retheme or extend. This codelab covers the extend case, for screens and cards the configuration document cannot express.

## Step 2 · Tour the example extension

1. Stop `pnpm dev` if it is running, then start the example application.

```shell
pnpm dev:example
```

   Open `http://localhost:5173` and sign in as `admin-user` with the password `admin`. The product name is OHS Example Portal and the colours are teal, from the example application's own configuration document.

2. Create one Schedule resource, so the example's extension has something to show.

```shell
PID=$(curl -s 'http://localhost:8080/fhir/Practitioner?_count=1&_elements=id' | jq -r '.entry[0].resource.id')
curl -s -X POST http://localhost:8080/fhir/Schedule -H 'Content-Type: application/fhir+json' -d "{
  \"resourceType\": \"Schedule\", \"active\": true,
  \"actor\": [{ \"reference\": \"Practitioner/$PID\" }],
  \"planningHorizon\": { \"start\": \"2026-09-01\", \"end\": \"2026-12-31\" } }"
```

3. Open `apps/ohs-player-web-example/src/extensions/schedules/manifest.ts` and match each field to the browser.

   | Manifest field | What you see |
   | --- | --- |
   | `routes` | The Schedules page at `/schedules` |
   | `nav` | Schedules in the sidebar between Users and Dashboard |
   | `widgets` | An Active Schedules card in the dashboard's top row |
   | `slots` | View schedules in each row menu on Users |
   | `flags` and `permissions` | The gates on all of the above |

4. Open `apps/ohs-player-web-example/src/extensions.ts`. The `extensions` array is the whole installation. Your extension joins it in Step 8.

**Checkpoint.** The sidebar reads Users, Schedules and Dashboard, and the top row shows Active Schedules before Total Users.

## Step 3 · Write the pages

A route's `load` imports a module whose default export is the page. A path can carry parameters.

1. Create the folder.

```shell
mkdir -p apps/ohs-player-web-example/src/extensions/practice
```

2. Create `PracticeListPage.tsx` in that folder.

```tsx
import type { Bundle, Practitioner } from '@medplum/fhirtypes';
import { useSearch, useTranslation } from 'ohs-player-web-core';
import {
  DataTable,
  EmptyState,
  Page,
  PageHeader,
  type DataTableColumn,
} from 'ohs-player-web-shell';
import { Link } from 'react-router-dom';

export default function PracticeListPage(): React.ReactElement {
  const { t } = useTranslation();
  const search = useSearch('Practitioner', { _count: '20' });
  const practitioners = ((search.data as Bundle<Practitioner> | undefined)?.entry ?? [])
    .map((entry) => entry.resource)
    .filter((resource): resource is Practitioner => Boolean(resource));

  const columns: DataTableColumn<Practitioner>[] = [
    {
      key: 'id',
      header: t('columnIdentifier'),
      mono: true,
      render: (p) => <Link to={`/practice/${p.id}`}>{p.id}</Link>,
    },
    { key: 'name', header: t('columnName'), render: (p) => p.name?.[0]?.family ?? '' },
  ];

  return (
    <Page>
      <PageHeader title={t('practiceTitle')} />
      <DataTable
        columns={columns}
        rows={practitioners}
        rowKey={(p) => p.id ?? ''}
        loading={search.isLoading}
        emptyState={<EmptyState title={t('practiceEmpty')} />}
      />
    </Page>
  );
}
```

   `useSearch` comes from the library and runs a FHIR search through the application's client. `Page`, `PageHeader`, `DataTable` and `EmptyState` come from the shell, so the page matches the built-in screens. `columnIdentifier` and `columnName` are shell message keys, so you do not declare them.

3. Create `PracticeDetailPage.tsx`.

```tsx
import type { Practitioner } from '@medplum/fhirtypes';
import { useResource, useTranslation } from 'ohs-player-web-core';
import { Page, PageHeader, Spinner } from 'ohs-player-web-shell';
import { useParams } from 'react-router-dom';

export default function PracticeDetailPage(): React.ReactElement {
  const { t } = useTranslation();
  const { id } = useParams();
  const read = useResource('Practitioner', id);
  const practitioner = read.data as Practitioner | undefined;

  return (
    <Page>
      <PageHeader title={t('practiceDetailTitle', { id: id ?? '' })} />
      {read.isLoading ? <Spinner /> : <pre>{JSON.stringify(practitioner?.name, null, 2)}</pre>}
    </Page>
  );
}
```

   `useParams` reads `id` from the route path you declare in Step 7.

## Step 4 · Write the dashboard widgets

A widget's `load` imports a module whose default export is the card. There are three regions. `kpi` is the row of totals across the top, `main` is the wide column below it, and `side` is the narrow column beside that. The built-in cards use orders 10 to 40 in each region.

1. Create `PracticeKpiWidget.tsx`. It uses the shell's `StatCard`, so it matches the built-in totals.

```tsx
import type { Bundle } from '@medplum/fhirtypes';
import { useSearch, useTranslation } from 'ohs-player-web-core';
import { IconGroup, StatCard } from 'ohs-player-web-shell';

export default function PracticeKpiWidget(): React.ReactElement {
  const { t } = useTranslation();
  const count = useSearch('Practitioner', { _summary: 'count' });

  return (
    <StatCard
      label={t('practiceKpi')}
      value={(count.data as Bundle | undefined)?.total}
      loading={count.isLoading}
      badgeColor="var(--ohs-sys-color-primary)"
      glyph={IconGroup}
    />
  );
}
```

2. Create `PracticeMainWidget.tsx`.

```tsx
import { useTranslation } from 'ohs-player-web-core';
import { Card, CardHeader } from 'ohs-player-web-shell';

export default function PracticeMainWidget(): React.ReactElement {
  const { t } = useTranslation();
  return (
    <Card>
      <CardHeader title={t('practiceMainTitle')} description={t('practiceWidgetBody')} />
    </Card>
  );
}
```

3. Create `PracticeSideWidget.tsx` as a copy of the main widget, with the function renamed to `PracticeSideWidget` and the title key changed to `practiceSideTitle`.

The top row holds at most four cards, built-in and extension cards together.

## Step 5 · Add an action to the Users screen

A slot is a named place in a screen that renders every contribution registered for it and passes each one the slot's context. `users.rowActions` is the row menu of the Users table, and its context carries the row's `practitioner`. A slot contribution is a plain component with no `requires`, so it gates itself.

Create `OpenPracticeAction.tsx`.

```tsx
import {
  FeatureGuard,
  OhsDropdownMenu,
  PermissionGuard,
  useTranslation,
} from 'ohs-player-web-core';
import type { SlotContexts } from 'ohs-player-web-shell';
import { useNavigate } from 'react-router-dom';

export function OpenPracticeAction({
  context,
}: Readonly<{ context: SlotContexts['users.rowActions'] }>): React.ReactElement | null {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const { id } = context.practitioner;
  if (!id) return null;

  return (
    <FeatureGuard flag="practice">
      <PermissionGuard permission="practice.view" fallback={null}>
        <OhsDropdownMenu.Item
          className="ohs-dropdown-item"
          onSelect={() => void navigate(`/practice/${id}`)}
        >
          {t('practiceOpen')}
        </OhsDropdownMenu.Item>
      </PermissionGuard>
    </FeatureGuard>
  );
}
```

`SlotContexts` is typed per slot, so `context.practitioner` is a Practitioner and a misspelled slot name fails to compile. `users.rowActions` is the only slot the shell offers.

## Step 6 · Add a form

An extension can ship FHIR Questionnaires, which the host keeps under the manifest's id. Read one with `useExtensionQuestionnaire` and render it with the library's form components.

1. Create `intakeQuestionnaire.ts`.

```ts
import type { Questionnaire } from 'ohs-player-web-core';

export const intakeQuestionnaire: Questionnaire = {
  resourceType: 'Questionnaire',
  status: 'active',
  item: [
    { linkId: 'reason', text: 'Reason for visit', type: 'string', required: true },
    { linkId: 'notes', text: 'Notes', type: 'text' },
  ],
};
```

2. Create `PracticeIntakePage.tsx`.

```tsx
import {
  QuestionnaireFields,
  useQuestionnaireFormState,
  useTranslation,
  type Questionnaire,
} from 'ohs-player-web-core';
import { EmptyState, Page, PageHeader, useExtensionQuestionnaire } from 'ohs-player-web-shell';

function IntakeForm({ questionnaire }: Readonly<{ questionnaire: Questionnaire }>) {
  const { answers, setAnswer } = useQuestionnaireFormState(questionnaire);
  return <QuestionnaireFields questionnaire={questionnaire} answers={answers} setAnswer={setAnswer} />;
}

export default function PracticeIntakePage(): React.ReactElement {
  const { t } = useTranslation();
  const questionnaire = useExtensionQuestionnaire('practice', 'intake');

  return (
    <Page>
      <PageHeader title={t('practiceIntakeTitle')} />
      {questionnaire ? (
        <IntakeForm questionnaire={questionnaire} />
      ) : (
        <EmptyState title={t('practiceEmpty')} />
      )}
    </Page>
  );
}
```

Saving the answers means mapping them to FHIR resources, submitting them with the library's FHIR hooks and writing an audit event, as the reference application's user screens do. That is outside this codelab.

## Step 7 · Write the manifest

1. Create `manifest.ts`.

```ts
import { IconGroup, type PortalExtension } from 'ohs-player-web-shell';
import { intakeQuestionnaire } from './intakeQuestionnaire';
import { OpenPracticeAction } from './OpenPracticeAction';

const requires = { flag: 'practice', permission: 'practice.view' };

export const practiceExtension: PortalExtension = {
  id: 'practice',
  routes: [
    { id: 'list', path: '/practice', load: () => import('./PracticeListPage'), requires },
    { id: 'intake', path: '/practice/intake', load: () => import('./PracticeIntakePage'), requires },
    { id: 'detail', path: '/practice/:id', load: () => import('./PracticeDetailPage'), requires },
  ],
  nav: [
    { id: 'list', to: '/practice', labelKey: 'navPractice', order: 12, icon: IconGroup, requires },
  ],
  widgets: [
    {
      id: 'kpi',
      region: 'kpi',
      order: 5,
      load: () => import('./PracticeKpiWidget'),
      requires,
      titleKey: 'practiceKpi',
      category: 'widgetCategoryPractice',
    },
    {
      id: 'main',
      region: 'main',
      order: 25,
      load: () => import('./PracticeMainWidget'),
      requires,
      titleKey: 'practiceMainTitle',
      category: 'widgetCategoryPractice',
    },
    {
      id: 'side',
      region: 'side',
      order: 25,
      load: () => import('./PracticeSideWidget'),
      requires,
      titleKey: 'practiceSideTitle',
      category: 'widgetCategoryPractice',
    },
  ],
  slots: [{ id: 'open', slot: 'users.rowActions', order: 20, component: OpenPracticeAction }],
  questionnaires: { intake: intakeQuestionnaire },
  messages: {
    navPractice: 'Practice',
    practiceTitle: 'Practice',
    practiceDetailTitle: 'Practitioner {{id}}',
    practiceIntakeTitle: 'Intake',
    practiceEmpty: 'Nothing to show',
    practiceKpi: 'Practitioners',
    practiceMainTitle: 'Main column widget',
    practiceSideTitle: 'Side column widget',
    practiceWidgetBody: 'Contributed by the practice extension',
    practiceOpen: 'Open in practice',
    widgetCategoryPractice: 'Practice',
  },
  flags: { practice: true },
  permissions: { 'practice.view': ['admin'] },
};
```

2. Note what the main fields do.

   - `id` must be unique among the application's extensions. Contributed ids become `practice.list`, `practice.kpi` and so on, so they never clash with another extension's.
   - `requires` gates routes, sidebar entries and widgets in a fixed order. The flag comes first, then the signed-in session, then the permission.
   - `messages`, `flags` and `permissions` merge into the application's configuration. An extension cannot replace a key that the application, the library or another extension already declares, and the configuration document can override the extension's values.
   - `titleKey` and `category` name a widget in the Add widget list and group it there.

3. Run the type check.

```shell
pnpm --filter ohs-player-web-example typecheck
```

   It reports no errors. `PortalExtension` is bound to the shell's own regions and slots, so a region or slot the shell does not have would already fail here.

## Step 8 · Install the extension

1. Add the manifest to `apps/ohs-player-web-example/src/extensions.ts`.

```ts
import type { PortalExtension } from 'ohs-player-web-shell';
import { practiceExtension } from './extensions/practice/manifest';
import { schedulesExtension } from './extensions/schedules/manifest';

export const extensions: readonly PortalExtension[] = [schedulesExtension, practiceExtension];
```

2. The example application's configuration document lists its dashboard cards, so the practice widgets appear only once the document places them. Replace the `dashboard` field in `apps/ohs-player-web-example/public/portal-config.json`.

```json
"dashboard": {
  "layout": {
    "kpi": ["practice.kpi", "schedules.active", "kpi.users"],
    "main": ["recent.users", "practice.main"],
    "side": ["chart.usersByStatus", "practice.side"]
  },
  "available": ["kpi.*", "recent.users", "chart.*", "schedules.*", "practice.*"],
  "userCustomization": true
}
```

3. Reload the browser. The development server picks up both files.

## Step 9 · Check every contribution

Signed in as `admin-user`, check each row.

| Where | Expected |
| --- | --- |
| Sidebar | Users, Practice, Schedules, Dashboard |
| `/practice` | Practitioners, each id linking to its detail page |
| `/practice/intake` | A form with a required Reason for visit and Notes |
| Dashboard top row | Practitioners, Active Schedules, Total Users |
| Add widget list | A Practice group with three widgets |
| Users row menu | View schedules, then Open in practice |

Then change who sees it.

1. Sign in as `manager-user`. Everything above is hidden, because `practice.view` lists only `admin`.
2. Add `"permissionMap": { "practice.view": ["admin", "care-team-manager"] }` to the document and reload. The manager now sees it all.
3. Add `"flags": { "practice": false }` and reload. It is gone for everyone, and `/practice` shows Page not found.
4. Remove both changes and sign back in as `admin-user`.

## Step 10 · Break the manifest

The host checks every manifest before the first render. In development a failure stops the page and the browser console names the problem. Make each change in `manifest.ts`, reload, read the console, then undo it.

| Change | Console message |
| --- | --- |
| `region: 'footer'` | `Extension "practice" is invalid: widgets[0].region must be one of "kpi", "main", "side".` |
| `slot: 'users.header'` | `Extension "practice" is invalid: slots[0].slot must name a slot: "users.rowActions".` |
| `path: 'practice'` | `Extension "practice" is invalid: routes[0].path must be a path starting with "/".` |
| `path: '/schedules'` | `Extension "practice" declares route path "/schedules", which extension "schedules" already declares.` |
| `navUsers: 'x'` in `messages` | `Extension "practice" declares message key "navUsers", which the host already declares.` |
| `permissions` removed | `Extension "practice": route "list" requires permission "practice.view", which is not in the permission map.` |
| `id: 'schedules'` | `Extensions at positions 0 and 1 both use the id "schedules".` |

The first three are also type errors, so `pnpm typecheck` catches them before the application runs.

A production build reports the same failure to the error callback, drops the failing extension, and renders the application with every valid extension. To see it, remove `permissions`, which still compiles, then build and preview.

```shell
pnpm --filter ohs-player-web-example build
pnpm --filter ohs-player-web-example preview -- --port 5173 --strictPort
```

The application renders without Practice. Put `permissions` back.

A widget that crashes is contained too. Add `throw new Error('boom')` at the top of `PracticeSideWidget` and reload. Only that card turns into an error card. Remove the line.

## Step 11 · Test the manifest

1. Create `manifest.test.ts` in the `practice` folder.

```ts
import { validateExtensionManifest } from 'ohs-player-web-core';
import { DASHBOARD_REGIONS, SLOT_NAMES } from 'ohs-player-web-shell';
import { describe, expect, it } from 'vitest';
import { practiceExtension } from './manifest';

describe('practice manifest', () => {
  it("passes validateExtensionManifest with the shell's regions and slots", () => {
    const result = validateExtensionManifest(practiceExtension, {
      regions: DASHBOARD_REGIONS,
      slots: SLOT_NAMES,
    });

    expect(result.success ? [] : result.errors).toEqual([]);
  });
});
```

2. Run the example application's tests.

```shell
pnpm --filter ohs-player-web-example test
```

   Your test passes. `host.test.tsx` fails, because it asserts the example's exact sidebar and top row, and the practice extension changes both. Update its expectations, or remove `practiceExtension` from `extensions.ts` when you finish.

To test pages and widgets on their own, follow `SchedulesPage.test.tsx` in the schedules extension. It mocks the library hooks, renders the page, and covers the loaded, loading, empty and error states with an accessibility check.

## Troubleshooting

### The page is blank after you install the extension

The host rejected the manifest. The browser console names the extension, the field and what it expected.

### The widgets do not appear on the dashboard

The example's document has a `dashboard.layout`, which replaces the default as a whole. Add the `practice` ids as in Step 8.

### Open in practice is missing from the row menu

The action gates itself on the `practice` flag and the `practice.view` permission. Check both for the signed-in user.

## Congratulations

You added a whole feature to the Portal without changing the shell, and saw how the host protects the application from a broken extension.

### What we have covered

- The manifest and its routes, sidebar entries, widgets, slots, questionnaires, messages, flags and permissions
- Pages and widgets built from library hooks and shell components
- Gating by flag, session and permission, and overriding both from the configuration document
- Startup checks, clashes with the host and other extensions, and a crashing card being contained
- A manifest test against the shell's regions and slots

### Next steps

- [Extend the Web Portal](/extend/web-portal-extensions/) for the full extension reference
- [Configure the Web Portal without a rebuild](/tutorials-and-codelabs/web-portal-configure/) to tune what your extension adds
