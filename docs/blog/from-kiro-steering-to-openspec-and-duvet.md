# How I migrated from Kiro steering to OpenSpec and Duvet

Which version of React did OfferPlus use? My [Kiro steering file](https://github.com/chenyuan99/offerplus/blob/b7096532297bca431316ea3897047e2993ac55af/.kiro/steering/tech.md#L12-L15) said React 18. In the same commit, [`frontend/package.json`](https://github.com/chenyuan99/offerplus/blob/b7096532297bca431316ea3897047e2993ac55af/frontend/package.json#L40) specified `^19.2.7`.

Changing an 8 to a 9 would have fixed the discrepancy until the next major upgrade. I’d already migrated the feature specs to OpenSpec. The file giving my coding assistant the wrong answer was one I’d deliberately kept.

## What I left behind the first time

[Kiro steering](https://kiro.dev/docs/steering/) gave the coding assistant background on the project. My feature plans lived separately in `.kiro/specs/`. I tackled those first.

The [old H-1B viewer requirements](https://github.com/chenyuan99/offerplus/blob/4ac09016d1a68e5c67a1a23c2fd652c25bf7c646/.kiro/specs/h1b-data-viewer/requirements.md#L3-L17) described an HTML page reading `sample.json`. A few lines down, they said the table should show 50 records on the first page. One detail had aged much better than the other.

By then, the explorer queried Supabase. I kept the [first 50 results as an initial-load scenario](https://github.com/chenyuan99/offerplus/blob/a822b650fb91137d922ff48b271cb6141e12e4c9/openspec/specs/h1b-explorer/spec.md#L3-L17). I folded the viewer and filter plans into one `h1b-explorer` spec and rewrote the prompt integration as `jobgpt`. [Three Kiro specs became two OpenSpec specs](https://github.com/chenyuan99/offerplus/pull/217). I left steering in place as general documentation.

When I [removed the outdated steering files](https://github.com/chenyuan99/offerplus/pull/368) later, I kept the [naming conventions](https://github.com/chenyuan99/offerplus/blob/1e095c5bf0cba53f8f377e450082eca9e9eddf7e/AGENTS.md#L109-L115) in `AGENTS.md`. A package manifest can tell me which React version to use. It can’t tell me that I want component filenames in PascalCase.

Here’s how I sort a file like that now, one sentence at a time.

| Question | Where I put the answer |
| --- | --- |
| What should a contributor do consistently? | `AGENTS.md` for rules like how to name a component. |
| What context does someone need to plan a change? | `openspec/config.yaml` for a short map of the system. I leave versions in manifests. |
| What behavior do we agree to preserve? | `openspec/specs/` for accepted requirements and observable scenarios. |
| What do we want to change? | `openspec/changes/` for a proposal and the specific edits it would make to those requirements. |

TaxFront had no Kiro feature specs to move. I’d already [used Duvet to link an accepted OpenSpec filing spec to code and tests](https://github.com/chenyuan99/TaxFront/pull/156). When I [retired the Flask-era steering](https://github.com/chenyuan99/TaxFront/pull/215), I added [project context](https://github.com/chenyuan99/TaxFront/blob/8a59614b68ffeeb1476cd25467683e5a6660f512/openspec/config.yaml#L3-L12) distinguishing the browser-local worksheet from the signed-in dashboard and kept frontend conventions in `AGENTS.md`. The filing requirements and citations stayed put.

## Does Dark survive a reload?

The OfferPlus [theme requirement](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/openspec/changes/add-dark-mode/specs/theme-preferences/spec.md#L3-L14) says that if I select Dark, the app should remember my choice on the next page load. From that requirement in the [Duvet](https://github.com/awslabs/duvet) report, I can jump to the hook that saves the preference and the test that checks it. Both carry the same two comments.

```ts
//= openspec/changes/add-dark-mode/specs/theme-preferences/spec.md#requirement-theme-selection-and-persistence
//# The system SHALL expose a theme selector with System, Light and Dark options in the common navigation and persist the selected preference locally.
```

The first line points to the requirement’s section. The second quotes the sentence Duvet should match. The [configuration at that revision](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/.duvet/config.toml#L199-L217) marks the test file with `type = "test"`, so Duvet can distinguish the two roles.

The [React hook](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/frontend/src/hooks/useThemePreference.ts#L34-L71) reads the saved preference on mount and writes the selection to local storage. The [test](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/frontend/src/test/ThemeSelector.test.tsx#L48-L66) clicks Dark, checks the stored value, unmounts the selector and renders it again. Dark is still selected.

But the [mock storage](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/frontend/src/test/ThemeSelector.test.tsx#L20-L26) survives the remount. The browser never reloads. To verify the full scenario, I’d select Dark in a browser, reload the page and check the selected option and the rendered theme.

To see which mistakes the tools could catch, I made two edits in a scratch copy of the theme files.

| What I changed | Theme tests | Strict Duvet report |
| --- | --- | --- |
| Removed only the two comments above the remount test | All four passed | Failed with `Citation missing test` |
| Restored the comments and removed the storage write | The test got `null` instead of `dark` | Passed |

The first edit made a working test disappear from the report. The second left a broken implementation fully cited. Duvet checks the links. The test runner executes the assertions. I still have to decide whether those assertions cover the scenario.

## When should a missing citation fail CI?

In OfferPlus I want to see the evidence while I’m reviewing a proposed behavior. The [pull request workflow](https://github.com/chenyuan99/offerplus/blob/796841db15d79a742a052687875a177c3e79bce4/.github/workflows/traceability.yml#L20-L33) checks that active spec changes are registered, validates OpenSpec and runs `duvet report --ci --require-citations --require-tests` with snapshot output disabled. Missing implementation or test citations fail the check. [Checking registration](https://github.com/chenyuan99/offerplus/pull/376) matters because an omitted spec can escape the coverage check entirely.

In TaxFront I wanted to see the gaps in [one accepted filing spec](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.duvet/config.toml#L3-L5). The [pilot workflow](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.github/workflows/duvet.yml#L36-L44) publishes an advisory report. [Removing the saved-profile test citation](https://github.com/chenyuan99/TaxFront/pull/156) left only the implementation link. The report still built successfully. Pending proposals were outside the pilot.

Tracking proposals adds one chore. When I [sync a change into the accepted spec and archive it](https://github.com/Fission-AI/OpenSpec/blob/v2.4.2/docs/concepts.md), I check the accepted wording and section ID, update the configured target and both citations together, then rerun the checks. I search for the old path before I close the PR.

## What else can I trace?

In [ThisWeekInGithub](https://github.com/chenyuan99/ThisWeekInGithub/pull/7), I use the same approach for an editorial decision. When can I call a project *tested*? The [weekly pipeline rule](https://github.com/chenyuan99/ThisWeekInGithub/blob/8a7363fb9ee2700a0c1f6b3ff8dfec477f716cc9/openspec/specs/weekly-pipeline/spec.md#L41-L47) requires a test record. The [Python validator](https://github.com/chenyuan99/ThisWeekInGithub/blob/8a7363fb9ee2700a0c1f6b3ff8dfec477f716cc9/scripts/quality.py#L16-L31) enforces it, and the [test](https://github.com/chenyuan99/ThisWeekInGithub/blob/8a7363fb9ee2700a0c1f6b3ff8dfec477f716cc9/tests/test_quality.py#L9-L23) tries the label with and without that record. I can automate the check for evidence and still leave the judgment about its quality to an editor.

In [StageLight App](https://stagelightapp.com/), my theatre diary app, I use OpenSpec and Duvet to link requirements to Swift code and tests. I can also follow those links in reverse. Before I loosen a Swift assertion, I can go back to the requirement and ask what a user could lose while the test still passes.

## Start with one assertion

Pick a test you’d be reluctant to delete. Find the requirement it protects, then compare the exact words to what the test observes. Even on paper, the difference between *remount* and *reload* is worth finding.

To try the citation experiment with a small example, run this from your project root with Git, Node.js and npm available.

```sh
npx skills add chenyuan99/openspec-duvet-skill
```

The skill includes a [pagination example](../../README.md#try-it). For the checks, use Node.js 22.20.0 or newer, OpenSpec 2.4.2 via npx and Duvet 0.4.2 installed with Cargo (Rust 1.88+). Follow the [setup instructions](../../README.md#install), copy the example into a temporary directory and run it once intact. Delete just the two citation lines in `pages.test.mjs` and rerun the tests and the strict report. Both tests should pass, and Duvet should flag the missing test link.
