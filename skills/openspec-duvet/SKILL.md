---
name: openspec-duvet
description: Connect Fission-AI OpenSpec requirements to implementation and tests with AWS Duvet. Use when adopting traceability, updating citations after a spec change or archive, or auditing keyword strength, missing extractions and stale coverage.
---

# OpenSpec and Duvet

For an audit, report findings without editing project files. For adoption, start with one observable behavior and follow it from the spec to a concrete assertion.

## Check the project first

- Confirm the intended branch and project root before setup. Read project instructions, OpenSpec schema and configuration, and CI. Check whether `.duvet/config.toml` is tracked or generated. A clean checkout may lack it until the project's generator runs. For requested OpenSpec setup, `openspec init --tools none` scaffolds a project without adding agent integrations.
- Identify the actual runners, versions, tracked specs, source patterns and advisory or blocking policy. For Cargo installs, check the matching install root with `cargo install --list` (Duvet 0.4.2 lacks `--version`). Check whether CI triggers cover changes to the configuration, specs and every implementation and test root. If a tool is unavailable locally, mark it skipped and cite any matching CI evidence with its commit.
- Before editing, read [requirement checks](references/requirements.md) for project rules, scope and CI options. Establish current findings and a reviewed inventory on the base revision when possible.
- Locate generated requirements, reports and any expected snapshot. Use a scratch copy for audits or experiments. Keep disposable output out of commits and preserve reviewed baselines.

## Choose the requirement

1. If needed, generate the config in a scratch copy first. Compare the intended scope with `[[specification]]` sources. For a project tracking all active deltas, check `openspec/changes/*/specs/*/spec.md` excluding archives. Flag unregistered paths, accounting for documented exceptions and synchronized targets. For an accepted-only pilot, check just the selected capabilities. Both CLIs can pass with an unregistered spec.
2. Use `openspec list --specs --json` and `openspec list --json` to find the accepted capability and any work in progress. Cite `openspec/specs/<capability>/spec.md` for established behavior. For a regression, test and restore the existing contract.
3. For a behavior change, reuse the matching proposal or start one with `openspec new change <id>`. Follow `openspec status --change <id>` and `openspec instructions <artifact> --change <id> --json`. In the default workflow, put deltas in `openspec/changes/<id>/specs/<capability>/spec.md`. Use `## ADDED Requirements` for new behavior. Under `## MODIFIED Requirements`, retain the matching heading and include the entire updated requirement with all surviving scenarios.
4. Give each `### Requirement: ...` a unique, stable title and a precise, testable obligation. For tracked bodies here, use uppercase MUST or SHALL (MUST NOT or SHALL NOT for prohibitions). This is project policy. Confirm intent before changing case or strength. Keep recommendations, permissions and ordinary prose distinct. Under `#### Scenario: ...`, write concrete **WHEN** inputs and **THEN** outcomes. Include relevant boundaries and errors. Map each scenario to an assertion or identify the gap.

## Connect code and tests

- **Generated config.** Reuse automatic discovery and shared source patterns. Put exceptions in the project's tracked inputs and leave generated output unedited. See [OfferPlus generation and parallel changes](references/adoption.md#generated-config-in-offerplus).
- **Handwritten config.** Follow the bundled [configuration](assets/example/.duvet/config.toml) and [spec](assets/example/openspec/specs/pagination/spec.md). Register each tracked Markdown file with `[[specification]]`, `source` and `format = "markdown"`. Add separate `[[source]]` patterns for the [implementation](assets/example/pages.mjs) and [tests](assets/example/pages.test.mjs). Set `type = "test"` on test patterns.

For mixed files use `//= type=test` between the target and quote on test annotations.

Place this pair beside both the responsible code and the assertion, substituting the actual path, Duvet section ID and exact normative sentence.

```js
//= openspec/specs/pagination/spec.md#requirement-page-count
//# For a positive page size, the paginator MUST count each partial page as one full page.
```

Use project-relative paths. Check the extracted target in `.duvet/requirements/` or the report, especially for punctuation or duplicate headings. For languages with other comment syntax configure the source's `comment-style`, for example `{ meta = "--=", content = "--#" }` for SQL.

If a project tracks proposals, cite the active delta until it is synchronized. After a merge, move, rename or archive, search for the old path, fragment and wording. Reconcile the accepted spec, implementation and assertions before updating both citations and the configured source. Remove obsolete entries, avoid tracking the same obligation twice and keep archived history out of active coverage.

## Verify independently

- If configuration is generated, rebuild it before reporting, including after merging branches or archiving. Stop on generation errors. Check that each intended spec and source appears with the correct role, especially when test and implementation globs overlap.
- Run `openspec validate <id> --strict` for each affected change or spec. Use `--type change` or `--type spec` for ambiguous names, or `openspec validate --all --strict` for project-wide validation.
- Run the [checker](scripts/check_requirements.py) from the project root with `python3 -I "$skill/scripts/check_requirements.py"`, setting `skill` to this installed directory and putting Duvet 0.4.2 on PATH. Include the project’s `--baseline` and `--advisory` options where applicable. [Check individual extracted quotes and review inventory changes](references/requirements.md#review-inventory-changes) even when the strict report passes.
- For **strict coverage** with snapshot output disabled, run `duvet report --ci --require-citations --require-tests`. Confirm the intended requirements were extracted and both implementation and test citations appear.
- With **snapshot output** enabled, [Duvet 0.4.2](https://github.com/awslabs/duvet/blob/v0.4.2/duvet/src/report.rs#L204-L207) compares the expected snapshot in CI and skips the ordinary coverage check even with both flags. A matching baseline can lack test citations. Never regenerate the expected snapshot automatically. If both checks are required, retain the comparison and run a separate strict check with snapshot output disabled in an otherwise identical scratch configuration.
- For **advisory coverage**, run `duvet report --ci=false` only where report outputs are disposable. It writes any configured snapshot. Surface report errors and list missing roles even on success. Check individual links in HTML and source because multiple citations can share one role.
- For missing links check source patterns, comment syntax, test classification and the target. For stale quotes compare the changed behavior against the old assertion. Fix the mismatch at its source. Avoid adding exceptions just to clear a failure.
- Run the project's behavioral tests. Inspect whether each scenario's outcome is actually asserted.
- Report spec validation, body checks, extraction and inventory comparison, citation coverage and test execution separately, with file locations, missing scenarios and skipped checks. Duvet matches annotations. It does not execute tests or prove that an assertion exercises the cited code.

For contrasting project policies, see [OfferPlus and TaxFront](references/adoption.md). To try the standalone example, copy the entire `assets/example` directory including `.duvet` to a scratch location. Inside it run `openspec validate --all --strict`, `node --test pages.test.mjs` and both the checker and strict Duvet commands above.
