# Adoption examples

These public snapshots show existing OpenSpec and Duvet workflows. Neither snapshot includes this skill. The prompts below are proposed uses after a project-local installation. Check the current branch instructions before applying them. Run commands from the respective project root with frontend dependencies installed.

## OfferPlus

[OfferPlus on develop](https://github.com/chenyuan99/offerplus/tree/develop) tracks an active change. Follow the [theme preference requirement](https://github.com/chenyuan99/offerplus/blob/d2dda017ebc809a1ab65973bac84be254247847c/openspec/changes/add-dark-mode/specs/theme-preferences/spec.md#L3-L18) through [useThemePreference](https://github.com/chenyuan99/offerplus/blob/d2dda017ebc809a1ab65973bac84be254247847c/frontend/src/hooks/useThemePreference.ts#L34-L71) to the [remount test](https://github.com/chenyuan99/offerplus/blob/d2dda017ebc809a1ab65973bac84be254247847c/frontend/src/test/ThemeSelector.test.tsx#L48-L66). The hook writes the selection to browser storage. The test chooses Dark, remounts the selector and checks the selected option.

The [Duvet configuration](https://github.com/chenyuan99/offerplus/blob/d2dda017ebc809a1ab65973bac84be254247847c/.duvet/config.toml#L199-L217) classifies the test file separately. Follow the [strict check](https://github.com/chenyuan99/offerplus/blob/d2dda017ebc809a1ab65973bac84be254247847c/AGENTS.md#L29-L36).

```sh
openspec validate add-dark-mode --strict
(cd frontend && npm test -- --run src/test/ThemeSelector.test.tsx)
duvet report --ci --require-citations --require-tests
```

**Try this prompt**

> Use openspec-duvet to audit add-dark-mode. With synthetic browser storage, distinguish what the remount test proves from what requires a page reload. List the targets to update when the change is archived.

## TaxFront

[TaxFront on main](https://github.com/chenyuan99/TaxFront/tree/main) tracks the [accepted filing spec](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/openspec/specs/tax-filing/spec.md#L9-L21). Follow the saved profile from [ProfileResources](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/frontend/src/components/FederalFormResources.tsx#L19-L53) to the [mocked account-switch test](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/frontend/src/components/TaxForms.test.tsx#L51-L78). The component reads a saved year and status. The test changes simulated accounts and checks that previously displayed links disappear.

The [configuration](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.duvet/config.toml) scans broad source patterns. The test uses inline `//= type=test`. The [pilot workflow](https://github.com/chenyuan99/TaxFront/blob/2dd224deb5e14de50d2e618a62633092e20795cb/.github/workflows/duvet.yml#L35-L44) generates an advisory report. Review `duvet-report/index.html` and `duvet-report/snapshot.txt` for implementation and test links.

```sh
openspec validate tax-filing --strict
(cd frontend && npm test -- src/components/TaxForms.test.tsx)
mkdir -p duvet-report && duvet report --ci=false
```

**Try this prompt**

> Use openspec-duvet to review the saved-profile scenarios against the mounted test. Use two synthetic profiles with different years. Report missing assertions separately from missing annotations and keep the pilot advisory.
