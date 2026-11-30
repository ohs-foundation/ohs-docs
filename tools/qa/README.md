# Docs checks

These scripts compare facts on the docs pages with the code, packages and sites the pages describe. For example, they check that a Gradle module named on a page exists in its repository. They also check that each package version on a page is published on Maven Central.

Two workflows run the same seven checks on every page.

| | Pull request run | Scheduled run |
| --- | --- | --- |
| Workflow | [`docs-checks-pr.yml`](../../.github/workflows/docs-checks-pr.yml) | [`docs-checks.yml`](../../.github/workflows/docs-checks.yml) |
| Starts | On each pull request, from a branch or a fork | Monday, Wednesday and Friday at 06:17 UTC. You can also start it by hand with "Run workflow" |
| Checks | The pull request merged into its base branch | The latest commit on `main` |
| Fails on | New findings on the pages the pull request touches | Every finding |
| Artifact | `docs-checks-pr-<pull request number>-<attempt>`, kept for 14 days | `docs-checks-<run number>`, kept for 90 days |
| Time limit | 15 minutes | 20 minutes |

A run takes about 2 minutes. A run you start by hand on another branch checks that branch.

## What the checks cover

The checks read facts that have a fixed shape and one source. Examples are a module name in `settings.gradle.kts`, a version on Maven Central and a service in a Compose file.

The checks don't read prose, screenshots or code samples. A pass means the checks found nothing wrong with the facts they read. It doesn't mean the page is correct. [Gaps](#gaps) lists what the checks miss.

## The seven checks

| Check | Reads on the page | Compares with | Fails when | Shown, but never fails |
| --- | --- | --- | --- | --- |
| Links | Every outside link and section link in the built site | The live page, the headings on the target page, and `tools/routes.json` | A link answers 404 or a similar error. A section is missing. A deep link lands on the site's home page. A page is missing from `routes.json`, or its slug doesn't start with `/` | Redirects to another host. Links the site refuses (401, 403, 408, 425, 429, 999 or 500 to 599). Network errors. Sections after `#` that contain `:` or `/`, or start with `!`, because a script on the page reads them |
| Gradle modules | Module names in `./gradlew` commands | `settings.gradle.kts` in the repository named in `gradle-targets.json` | The module isn't in the settings file. The page has no entry in `gradle-targets.json` | Nothing |
| Package versions | Every `dev.ohs` package version | Maven Central. If Maven Central refuses or gives a bad answer, Google's mirror of it | Maven Central has no such version or package | Versions behind the latest. Versions found only on the mirror |
| Version agreement | The version a page gives for each library | The Current versions and Pairing tables in [`versions.md`](../../docs/fhir-foundations/versions.md) | A page gives a different version. The two tables disagree | A different artifact of the same library |
| Lists that match the code | The Path column of the Portal screens table | Every route in the Portal code, as set in `list-targets.json` | A route is in the code but not on the page, or on the page but not in the code | A path made of a listed parent path plus one parameter |
| Sentence claims | Sentences listed in `sentence-claims.json` | One rule per claim, which reads a value from the source | The source has a different value. The quoted sentence is gone from the page | Nothing |
| Commands | `docker compose`, `npm`, `pnpm` and `yarn` lines in shell code blocks | The repository folder in `command-targets.json`, read with `docker compose config` and `package.json` | A Compose file, profile, service, script, folder or `package.json` is missing. The page uses a different package manager. The page has no entry in `command-targets.json` | Built-in commands such as `pnpm install` |

The commands check follows a `cd` into a folder of the same repository.

A check is blocked when it can't read its source or finds nothing to compare. A blocked check fails the scheduled run, so a broken check can't pass without anyone noticing. Blocked links are the exception. The summary lists them under Not compared, and they never fail a run.

"Lists that match the code" is the only check that finds code no page mentions. Today it covers one list, the Portal routes. To add a list, write a reader in `check-lists.mjs` and add an entry to `list-targets.json`.

### Adding a sentence claim

No check reads prose. To check a sentence, add it as a claim in [`sentence-claims.json`](sentence-claims.json). Each claim does the following.

- It quotes the sentence, or part of it.
- It names the source that proves one value in the sentence. This is usually one file. It can also be a Compose file with its `.env` file, or a table on the same page.
- It says what it tests in `tests`, and what it doesn't test in `notTested`.

Add claims one at a time. Ask a reviewer to confirm that the claim's rule really tests the sentence.

## How a pull request run decides

A pull request run checks every page. It fails only on findings on the pages the pull request touches. The summary still lists the findings on other pages.

### Pages a pull request touches

[`touched.mjs`](touched.mjs) compares the merge commit with the base branch. A page counts as touched when the pull request does one of these things.

- It adds, changes or renames the page's `.md` or `.mdx` file under `docs/`.
- It adds, changes or removes the page's entry in `gradle-targets.json`, `command-targets.json`, `list-targets.json` or `sentence-claims.json`.

Removing a page doesn't count as touching it.

Some files affect every page. When a pull request changes one of them, every page counts as touched. These files are:

- `docs/fhir-foundations/versions.md`, `tools/routes.json`, `docusaurus.config.js`, `sidebars.js`, `package.json` and `package-lock.json`
- any file under `src/`, `static/` or `tools/scripts/`
- any file in `tools/qa/` other than the four targets files
- a top-level key in a targets file, other than `about` and the entries

Every page also counts as touched in these cases.

- `touched.mjs` fails.
- A targets file is broken in the pull request or on the base branch. Broken means it isn't valid JSON, or a list or claim id is missing or used twice. This applies even if `main` already had the problem.
- A touched page has no slug that starts with `/`.

### Findings already on main

A finding on a touched page doesn't fail the run if the latest run of `docs-checks.yml` on `main` had the same finding. "Same" means the same check, page and value. Line numbers don't matter.

This needs an earlier run on `main`. Until `docs-checks.yml` has run once there, a pull request fails on every finding on the pages it touches. To start that first run, open Docs checks in the Actions tab and choose "Run workflow" on `main`.

### Other reasons a pull request run fails

- A check couldn't read an item on a touched page, or an item that belongs to no page. A blocked site or a slow registry usually clears when you rerun.
- A check failed without a finding, or didn't run.
- A targets entry names a page that doesn't exist. This fails the run only when the pull request adds or changes the entry, or removes its page. An entry that was already broken on `main` doesn't fail the pull request.

A link that a site refuses doesn't fail the run. The summary asks you to open it by hand before you merge. When a pull request removes a targets entry but keeps the page, the summary asks you to confirm the removal.

### What a pull request run misses

- A failed run doesn't block a merge. To make it block, a maintainer makes "Docs checks on pull requests" a required status check for `main`. The workflows don't set this.
- A pull request can break a page it doesn't touch. For example, removing a heading can break a section link on another page. The run doesn't fail on that. The summary lists it under Not touched by this pull request, and the next scheduled run fails on it.
- Some pages go wrong with no docs change at all. For example, a code repository renames a module, or a new package version comes out. No docs pull request comes with these changes, so the scheduled run is what finds them.
- Such a change can still fail a pull request. If it lands after the last run on `main`, and a pull request touches the page, the finding counts as new. Fix the page in that pull request. Or run Docs checks by hand on `main`, then rerun the pull request check.

## Permissions and safety

- Both workflows have read-only permissions, `contents: read` and `actions: read`. They need no secrets and post nothing. They use `actions: read` to download an earlier run's artifact.
- The pull request workflow runs on `pull_request`, not `pull_request_target`. A pull request from a fork gets a read-only token.
- The checks don't run any command from the docs. The commands check reads `package.json` files. It also runs `docker compose config`, which reads Compose files and starts nothing. It needs the Docker CLI with the Compose plugin, which GitHub's runner has. It doesn't need the Docker daemon.
- A pull request runs its own copy of the checks. This means a pull request that changes `tools/qa`, the package files or the workflows can change its own result. Review those changes with care.
- GitHub asks a maintainer to approve the first run for a first-time contributor. GitHub doesn't run the workflow for a pull request with a merge conflict.

## When a run fails

### Pull request run

1. Open "Docs checks on pull requests" from the pull request's checks.
2. Read the headline. It gives each reason the run failed, for example "1 finding on pages this pull request touches, 13 on other pages".
3. Do each item under What to do.
4. Fix each finding under On touched pages. If the check is wrong, fix the check or its targets file in the same pull request.
5. Push your changes. The run starts again.

You don't need to fix the findings under Already on main or Not touched by this pull request.

### Scheduled run

1. Open the run from the Actions tab.
2. Read the headline. It gives each reason the run failed, for example "14 findings, 1 new compared with run 6".
3. Do each item under What to do.
4. Start with the new findings. Open the page and the source for each one.
5. If the page is wrong, fix it in a pull request to `main`. If the fix needs a decision or more work, open a GitHub issue.
6. If the check is wrong, fix the check or its targets file in `tools/qa`.

A finding fails every scheduled run until its fix is merged. An open issue doesn't stop it failing, because the run can't tell which issue covers it.

### Blocked links and versions

An outage at GitHub or Maven Central can block links and versions, so fewer findings may show. Rerun before you draw conclusions.

Maven Central often answers GitHub's runners with 429, too many requests. The versions check then reads Google's mirror at `maven-central.storage-download.googleapis.com`. If the mirror lists a version, the check counts it as published. If the mirror doesn't list it, the check leaves it unchecked, because the mirror can be a few hours behind. An unchecked version fails a scheduled run, and the summary lists it under What to do. A pull request run fails only when the unchecked version is on a touched page.

## Reading the summary

Each run writes a summary on its run page. Start there. [`job-summary.mjs`](job-summary.mjs) writes it, and it leaves out any section that is empty.

- The headline gives the result and every reason for it. "Docs checks did not finish" means the run stopped early.
- What to do lists the steps to take before you look at the findings.
- The checks table shows each check's result and what it read. The Result column covers every page. In a pull request run, the To fix here column shows what fails this pull request. In a scheduled run, the New column shows what is new since the earlier run.
- The findings come next. A scheduled run shows new findings first, then folds the findings the earlier run also had. A pull request run shows On touched pages first, then folds Already on main and Not touched by this pull request.
- Worth a look is folded. It lists things that never fail a run, such as redirects and versions behind the latest.
- Not compared is folded. It lists what the checks skipped, so a pass tells you nothing about these.

A count can drop because a site was blocked or a check changed. It doesn't always mean a page was fixed.

Each run also saves its reports as an artifact. Open them only when you need more than the summary shows. For example, the summary's tables stop at 50 rows.

| File | What it holds |
| --- | --- |
| `summary.json` | The result, the reasons, every finding, and the run it was compared with. A pull request run adds the touched pages, and marks each finding as touched or already on main |
| `links.json`, `source-paths.json`, `versions.json`, `version-agreement.json`, `lists.json`, `sentence-claims-check.json`, `commands.json` | One report for each check |
| `run-output.txt` | What `run.mjs` printed |
| `job-summary.md` | The summary as Markdown |
| `fallback.txt` | A short plain-text result. The run page shows it if the summary script fails |
| `status.txt` | Only present when the checks didn't run |
| `inputs/touched.json`, `inputs/compare/` | Pull request runs only. The touched pages, and the run the findings were compared with |

## Gaps

| What the checks miss | Example | Can it be added |
| --- | --- | --- |
| Prose about behaviour | A Portal page that describes old screens | One sentence claim at a time |
| Counts in sentences | "The four libraries" | Yes, once the list it counts is checked |
| Other lists | Compose services, environment variables, feature flags | Yes, one list at a time |
| Paths in prose and commands | `cd reference-app` on a page that only has Gradle commands | Yes, with medium effort |
| Gradle task names | `installDebug` | Only by running Gradle, because plugins create the tasks |
| Command line flags | Options on `java`, `mvn` and `docker run` lines | Only with a reader for each tool |
| Code samples | A Kotlin snippet that no longer compiles | Only by building the samples |
| Screenshots | A screen that has changed | Not planned |
| Links to sites that refuse scripts | A real 404 on a site that answers scripts with 403 | Partly. Check these links by hand now and then |
| Links that stay blocked | A page that always answers 503 | Yes. Flag links that are blocked in several runs in a row |
| Redirects within a site | A link that lands on a different page of the same site | Partly. Report same-site redirects for someone to read |
| Not found pages that answer 200 | A site's not found page at an old address | Partly. Look for a not found title |
| `versions.md` falling behind | A new `fhir-engine` release comes out, and `versions.md` still names the old one | Yes, small. Fail when a Current versions row is older than the latest release |
| Docs for a release | A page about a tagged release, while `main` has moved on | Yes, small. Let a target name a tag |
