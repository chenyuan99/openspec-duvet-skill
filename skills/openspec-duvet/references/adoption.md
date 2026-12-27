# Adoption examples

These examples use pinned public revisions. Check the current branch instructions before applying them. Run commands from the respective project root with frontend dependencies installed and the project CLIs available. Here `duvet` means Duvet 0.4.2.

## OfferPlus

[OfferPlus at 5386db9](https://github.com/chenyuan99/offerplus/tree/5386db9a521951a5214ee41149aff5db31f7b8ff) tracks active changes. Follow the [theme preference requirement](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/openspec/changes/add-dark-mode/specs/theme-preferences/spec.md#L3-L18) through [useThemePreference](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/frontend/src/hooks/useThemePreference.ts#L34-L71) to the [remount test](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/frontend/src/test/ThemeSelector.test.tsx#L48-L66). The test checks storage before unmounting and the selected option after remounting. A full page reload remains a separate behavior to verify.

The [Duvet configuration](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/.duvet/config.toml#L199-L217) classifies the test file separately and leaves snapshot output disabled. The [CI job](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/.github/workflows/resume-analysis.yml#L54-L59) installs Duvet with Cargo and runs the [strict check](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/AGENTS.md#L29-L38).

```sh
openspec validate add-dark-mode --strict
(cd frontend && npm test -- --run src/test/ThemeSelector.test.tsx)
duvet report --ci --require-citations --require-tests
```

In a scratch copy, removing the remount test citation alone fails with `Citation missing test`. After synchronization, retarget the configuration and both roles to the accepted spec, verify the section and quote again, and rerun the checks against the accepted capability.

**Try this prompt**

> Use openspec-duvet to audit add-dark-mode. With synthetic browser storage, distinguish what the remount test proves from what requires a page reload. List the targets to update when the change is archived.

### Generated config in OfferPlus

On branches with the [OfferPlus generator](https://github.com/chenyuan99/offerplus/blob/ec82da99a6d823f7b4c674caf2731341082eef71/scripts/traceability/check.py), use Python 3.11+ from the repository root. The earlier revision above uses handwritten config.

```sh
python3 -I scripts/traceability/check.py --generate &&
  duvet report --ci --require-citations --require-tests
```

The generator discovers active deltas by path, so parallel changes to the same capability can each register their own spec without editing a common file. Check [shared patterns](https://github.com/chenyuan99/offerplus/blob/ec82da99a6d823f7b4c674caf2731341082eef71/.duvet/base.toml) first. Only add exceptional paths in `.duvet/features/<feature>.toml`, as in [the artwork example](https://github.com/chenyuan99/offerplus/blob/ec82da99a6d823f7b4c674caf2731341082eef71/.duvet/features/owlffer-artwork.toml). The project combines `sources` and `tests` lists, giving tests precedence. Keep the generated `.duvet/config.toml` out of commits.

When archiving, add `accepted = ["openspec/specs/<capability>/spec.md"]` to the feature file and retarget both citation roles. Rebuild from a clean copy to avoid stale extracted requirements. When migrating a branch that edited the old config, preserve any unique paths from both sides in the tracked inputs and compare the resulting links and roles with the original reports.

## TaxFront

[TaxFront at 2dd224d](https://github.com/chenyuan99/TaxFront/tree/2dd224deb5e14de50d2e618a62633092e20795cb) tracks the [accepted filing spec](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/openspec/specs/tax-filing/spec.md#L9-L21). Follow the saved profile from [ProfileResources](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/frontend/src/components/FederalFormResources.tsx#L19-L53) to the [mocked account-switch test](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/frontend/src/components/TaxForms.test.tsx#L51-L78). The component reads a saved year and status. The test changes simulated accounts and checks that previously displayed links disappear.

The [pilot](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/AGENTS.md#L24-L30) covers only the accepted filing spec. Revisit citations after synchronizing proposals into that spec. The [configuration](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.duvet/config.toml) scans broad source patterns, so the test uses inline `//= type=test`. The [workflow](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.github/workflows/duvet.yml#L27-L44) invokes `"$HOME/.local/duvet/bin/duvet"` explicitly and publishes the advisory `openspec-traceability` artifact.

```sh
openspec validate tax-filing --strict
(cd frontend && npm test -- src/components/TaxForms.test.tsx)
mkdir -p duvet-report && duvet report --ci=false
```

Check `duvet-report/snapshot.txt` for both roles and follow each link in `duvet-report/index.html` to its source. In a scratch copy, removing the saved-profile test citation drops the test role but still returns success. Removing one of several test citations for a requirement can leave the snapshot unchanged. A stale quote can fail report generation even in advisory mode.

**Try this prompt**

> Use openspec-duvet to review the saved-profile scenarios against the mounted test. Use two synthetic profiles with different years. Report missing assertions separately from missing annotations and keep the pilot advisory.

## Check workflow triggers

At OfferPlus `5386db9` and TaxFront `2dd224d`, an extension-only PR could miss both projects' traceability checks. Compare the [OfferPlus extension sources](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/.duvet/config.toml#L383-L402) with its [path filters](https://github.com/chenyuan99/offerplus/blob/5386db9a521951a5214ee41149aff5db31f7b8ff/.github/workflows/resume-analysis.yml#L3-L24), and [TaxFront's extension sources](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.duvet/config.toml#L19-L23) with its [PR filters](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.github/workflows/duvet.yml#L9-L16). For a changed file, verify the check actually ran on that revision before citing CI as evidence.
