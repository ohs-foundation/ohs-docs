---
title: Codelab · Run the Web Portal from Source
description: Run the Web Portal development server against a local HAPI FHIR server and Keycloak, load sample data, and sign in with two roles.
slug: /tutorials-and-codelabs/web-portal-run-from-source/
sidebar_label: Run the Web Portal from Source
sidebar_position: 10
guide_type: Codelab
guide_status: ready
guide_focus: Get a working Portal development setup before you configure or extend it
repository: web-portal
---

## Step 1 · Before you begin

### What you will build

A local copy of the Web Portal running from its source repository on `http://localhost:5173`. It talks to a HAPI FHIR server and a Keycloak realm that run in Docker, and it has sample practitioners, locations, an organisation and care teams to show.

This is the setup the other Web Portal codelabs start from. If you only want to use the Portal, [run the Web Portal](/components/web-portal/run/) in the reference environment instead.

### What you will learn

- Which services the Portal talks to, and on which ports
- How to start those services with Docker Compose
- How to load sample data into HAPI FHIR
- How the development server keeps the browser on one origin
- How two sample users with different roles see different screens

### What you will need

- Node 22.13 or newer
- Corepack, which ships with Node, to install the pinned pnpm version
- Docker with Docker Compose ([get Docker](https://docs.docker.com/get-docker/))
- Git
- On Windows, WSL 2, because the repository scripts are written for a POSIX shell

Run every command from the repository root unless a step says otherwise.

## Step 2 · Get the code

1. Clone the repository and move into it.

```shell
git clone https://github.com/ohs-foundation/ohs-player-reference-web-portal.git
cd ohs-player-reference-web-portal
```

2. Turn on Corepack, so pnpm resolves to the version pinned in the `packageManager` field of `package.json`.

```shell
corepack enable
```

   On Node 22.13.x the bundled Corepack is too old to verify the pnpm download. If the next step fails with a signature error, run `npm install -g corepack@latest` and try again.

3. Install the workspace.

```shell
pnpm install
```

4. List the packages.

```shell
ls apps packages
```

   You see two applications and two packages. `ohs-player-web-core` is the library, with the FHIR client, sign-in, forms and feature flags. `ohs-player-web-shell` is the Portal frame and the extension host. `ohs-player-web` is the reference application you run in this codelab. `ohs-player-web-example` is a smaller application that installs one extension, and you use it in [Write a Web Portal extension](/tutorials-and-codelabs/web-portal-extension/).

## Step 3 · Start HAPI FHIR, Keycloak and the gateway

1. Start the three backing services.

```shell
docker compose up -d hapi-fhir keycloak ohs-info-gateway
```

   Naming the services skips the Portal image, which you do not need while you run the development server.

2. Wait for HAPI FHIR to answer.

```shell
curl -s http://localhost:8080/fhir/metadata | head -c 80
```

   You see the start of a `CapabilityStatement`. HAPI can take a minute or two the first time. If nothing prints, wait and run the command again.

3. Open `http://localhost:8090` in your browser. You see the Keycloak welcome page.

   Keycloak imports the `ohs` realm from `infra/keycloak/ohs-realm.json` when it starts. The realm has the `ohs-player-web` client and two users.

   | User | Password | Realm role |
   | --- | --- | --- |
   | `admin-user` | `admin` | `admin` |
   | `manager-user` | `manager` | `care-team-manager` |

4. Check the gateway.

```shell
curl -s http://localhost:8180/health
```

   You see `ok`. In this setup the gateway is an nginx proxy that forwards `/fhir/` to HAPI. It does not serve the user endpoints under `/api`, so creating users needs the reference environment, as [Set up Web Portal users](/tutorials-and-codelabs/web-portal-users/) explains.

**Checkpoint.** `docker compose ps` lists `hapi-fhir`, `keycloak` and `ohs-info-gateway` as running.

## Step 4 · Load sample data

1. Post the sample resources to HAPI.

```shell
FHIR_BASE_URL=http://localhost:8080/fhir pnpm seed
```

   The script sends one transaction Bundle. It creates the Demo Health Organization, ten practitioners named Seed User1 to Seed User10, five locations in a chain from Demo Country down to Demo Clinic, and two care teams called Primary Care Team and Secondary Care Team.

2. Count the practitioners.

```shell
curl -s 'http://localhost:8080/fhir/Practitioner?_summary=count'
```

   You see a Bundle with `"total":10`.

The script writes each resource with `PUT` and a fixed id, so running it again updates the same resources rather than adding copies.

## Step 5 · Run the Portal

1. Copy the example environment file.

```shell
cp .env.example .env
```

   Every `VITE_` value in it is a build-time fallback. `VITE_FHIR_BASE_URL` points the browser at `http://localhost:5173/fhir`, and the development server forwards `/fhir` to HAPI on port 8080 and `/api` to the gateway on port 8180. The browser never leaves the development server's own origin, so no cross-origin setup is needed.

2. Start the development server.

```shell
pnpm dev
```

   The script builds the library and the shell once, starts the reference application, and keeps both packages rebuilding as you edit them. When it is ready it prints `http://localhost:5173/`.

   The port is fixed. If something else holds port 5173, the server stops rather than moving to another port, because the Keycloak client only accepts redirects to that address.

3. Open `http://localhost:5173` and select **Sign in**. Keycloak opens.

4. Sign in as `admin-user` with the password `admin`.

   The Portal opens on the dashboard. The top row shows four totals, with 10 users, 5 locations, 1 organisation and 2 care teams.

5. Read the sidebar. It lists Dashboard, Users, Locations, Organisations, Care Teams, FHIR Viewer, Setup Wizard and Audit log.

6. Open **Users** and type `User3` in the search box. The table narrows to Seed User3.

**Checkpoint.** The four totals match the sample data. If a total is zero, run the seed from Step 4 again.

## Step 6 · Compare two roles

1. Open the account menu in the top bar and sign out.

2. Sign in as `manager-user` with the password `manager`.

3. Read the sidebar again. Setup Wizard and Audit log are gone, because their permissions, `setup.view` and `audit.view`, list only the `admin` role. The other screens stay, because `care-team-manager` holds their view permissions.

4. Sign out and sign back in as `admin-user` before you move on.

The mapping from permissions to roles is the `permissionMap` field of `apps/ohs-player-web/public/portal-config.json`. [Who can reach what](/configure/web-portal-access/) lists every permission.

## Troubleshooting

### Keycloak says the username or password is invalid

Use a realm user from the table in Step 3. The bootstrap administrator in `docker-compose.yml` signs in to the Keycloak console at `http://localhost:8090/admin`, not to the Portal.

### The realm users do not exist

Keycloak only imports the realm into an empty store. Remove the container and start it again.

```shell
docker compose rm -sf keycloak
docker compose up -d keycloak
```

### The seed fails on the metadata check

HAPI is still starting, or `FHIR_BASE_URL` points at the gateway. Use `http://localhost:8080/fhir`, which is HAPI directly.

### The Portal opens the Setup Wizard straight after sign-in

The FHIR server has no locations and no organisations, so the Portal treats it as a new instance. Load the sample data from Step 4, or follow [Set up a deployment with the Setup Wizard](/tutorials-and-codelabs/web-portal-setup-wizard/).

## Congratulations

You have the Portal running from source, with sample data and two users that see different screens.

### What we have covered

- The two packages and two applications in the repository
- HAPI FHIR on port 8080, Keycloak on port 8090 and the gateway on port 8180
- Loading sample data with `pnpm seed`
- The development server on its fixed port, forwarding `/fhir` and `/api`
- How the permission map decides what each role sees

### Next steps

- [Configure the Web Portal without a rebuild](/tutorials-and-codelabs/web-portal-configure/)
- [Set up a deployment with the Setup Wizard](/tutorials-and-codelabs/web-portal-setup-wizard/)
- [Write a Web Portal extension](/tutorials-and-codelabs/web-portal-extension/)
