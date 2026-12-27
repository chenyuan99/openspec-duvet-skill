---
name: openspec-duvet
description: Connect Fission-AI OpenSpec requirements to implementation and tests with AWS Duvet. Use when adopting traceability, updating citations after a spec change or archive, or auditing missing and stale coverage.
---

# OpenSpec and Duvet

Work from the project's root. For an audit, report findings without editing files. For adoption, start with one observable behavior and follow it from the spec to a concrete assertion.

## Choose the requirement

1. Read the project instructions, OpenSpec schema, `.duvet/config.toml` and existing checks. Respect the project's choice of accepted specs or active changes, source patterns and advisory or blocking checks. If OpenSpec is absent and setup is requested, `openspec init --tools none` scaffolds a project without adding agent integrations.
2. Use `openspec list --specs --json` and `openspec list --json` to find the accepted capability and any work in progress. Cite `openspec/specs/<capability>/spec.md` for established behavior. For a regression, test and restore the existing contract.
3. For a behavior change, reuse the matching proposal or start one with `openspec new change <id>`. Follow `openspec status --change <id>` and `openspec instructions <artifact> --change <id> --json`. In the default workflow, put deltas in `openspec/changes/<id>/specs/<capability>/spec.md`. Use `## ADDED Requirements` for new behavior. Under `## MODIFIED Requirements`, retain the matching heading and include the entire updated requirement with all surviving scenarios.
4. Give each `### Requirement: ...` a unique, stable title and a precise sentence with uppercase MUST or SHALL. Under `#### Scenario: ...`, write concrete **WHEN** inputs and **THEN** outcomes. Include relevant boundaries and errors. Map each scenario to an assertion or identify the gap.

## Connect code and tests

Use the bundled [configuration](assets/example/.duvet/config.toml) and [spec](assets/example/openspec/specs/pagination/spec.md) as a minimal pattern. Merge entries into existing configuration. Register each tracked Markdown file with `[[specification]]`, `source` and `format = "markdown"`. Add separate `[[source]]` patterns for the [implementation](assets/example/pages.mjs) and [tests](assets/example/pages.test.mjs). Set `type = "test"` on test patterns. For mixed files use `//= type=test` between the target and quote on test annotations.

Place this pair beside both the responsible code and the assertion, substituting the actual path, Duvet section ID and exact normative sentence.

```js
//= openspec/specs/pagination/spec.md#requirement-page-count
//# For a positive page size, the paginator MUST count each partial page as one full page.
```

Use project-relative paths. Check the extracted target in `.duvet/requirements/` or the report, especially for punctuation or duplicate headings. For languages with other comment syntax configure the source's `comment-style`, for example `{ meta = "--=", content = "--#" }` for SQL.

If a project tracks proposals, cite the active delta until it is synchronized. After a merge, move, rename or archive, search for the old path, fragment and wording. Reconcile the accepted spec, implementation and assertions before updating both citations and the configured source. Remove obsolete entries, avoid tracking the same obligation twice and keep archived history out of active coverage.

## Verify independently

- Run `openspec validate <id> --strict` for each affected change or spec. Use `--type change` or `--type spec` for ambiguous names.
- Run the project's behavioral tests. Inspect whether each scenario's outcome is actually asserted.
- For strict coverage run `duvet report --ci --require-citations --require-tests`. For an advisory pilot run `duvet report --ci=false` and inspect the generated report. Confirm the intended requirements were extracted and both source roles appear. A green report can miss a spec omitted from configuration.
- For missing links check source patterns, comment syntax, test classification and the target. For stale quotes compare the changed behavior against the old assertion. Fix the mismatch at its source. Avoid adding exceptions just to clear a failure.
- Report spec validation, test execution and citation coverage separately, with file locations, missing scenarios and skipped checks. Duvet matches annotations. It does not execute tests or prove that an assertion exercises the cited code.

For contrasting project policies, see [OfferPlus and TaxFront](references/adoption.md). To try the standalone example, copy the entire `assets/example` directory including `.duvet` to a scratch location. Inside it run `openspec validate --all --strict`, `node --test pages.test.mjs` and the strict Duvet command above.
