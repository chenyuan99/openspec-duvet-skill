# OpenSpec + Duvet

Trace an [OpenSpec](https://github.com/Fission-AI/OpenSpec) requirement to the code that implements it and the test that checks it. The [openspec-duvet skill](skills/openspec-duvet/SKILL.md) helps agents adopt [AWS Duvet](https://github.com/awslabs/duvet), review coverage and repair citations when specs change.

[How I migrated from Kiro steering to OpenSpec and Duvet](docs/blog/from-kiro-steering-to-openspec-and-duvet.md) follows a dark mode requirement from spec to test and shows how a passing test can disappear from a coverage report.

## Install

From the project root with Node.js, npm and Git available, run

```sh
npx skills add chenyuan99/openspec-duvet-skill
```

Choose your agent and project scope if prompted. For Codex, look for `.agents/skills/openspec-duvet/SKILL.md`. Start a new session to pick up the skill.

The skill includes a [requirement checker](skills/openspec-duvet/references/requirements.md) (Python 3.11+ standard library) and an example. For the checks below, use Node.js 22.20.0 or newer and Rust 1.88+ with Cargo. Prefer the project's pinned tools. To reproduce the example with the tested versions, put `duvet` on your PATH and run OpenSpec through npx.

```sh
cargo install duvet --version '=0.4.2' --locked
```

## Try it

From this checkout, copy the [pagination example](skills/openspec-duvet/assets/example) to a temporary directory. For a Codex installation, use `.agents/skills/openspec-duvet/assets/example` as the copy source instead.

```sh
skill="$PWD/skills/openspec-duvet"
demo=$(mktemp -d)
cp -R "$skill/assets/example/." "$demo/"
cd "$demo"
npx --yes @fission-ai/openspec@2.4.2 validate --all --strict
python3 -I "$skill/scripts/check_requirements.py"
node --test pages.test.mjs
duvet report --ci --require-citations --require-tests
```

Expect one valid spec, one matched Duvet quote, two passing tests and a Duvet report at `.duvet/reports/report.html`. Inspect the page count requirement for both links. This example leaves snapshot output disabled. When a project enables it, Duvet 0.4.2 compares snapshots in CI even with both strict flags. A match can hide a missing test citation. See [how to verify coverage separately](skills/openspec-duvet/SKILL.md#verify-independently).

Try each check in a fresh temporary copy.

- Change `MUST` to `must` in the spec and both quotes. Strict Duvet still passes. The checker flags the body and the missing extraction.
- Remove only the `//=` and `//#` lines in `pages.test.mjs`. The tests still pass, while the strict report fails with **Citation missing test**. An advisory `duvet report --ci=false` succeeds, so inspect the missing role in the report.
- Replace the entire quote after `//#` in `pages.test.mjs` with unrelated text. Even the advisory report fails to match the quote.
- Change `Math.ceil` to `Math.floor` with citations intact. The partial-page test fails while strict traceability still passes.

## Example prompts

- “Use openspec-duvet to add traceability for one accepted requirement in this project. Show me which scenarios have tests.”
- “Audit the changed spec with openspec-duvet. Find stale quotes or targets after the archive and report uncovered behavior.”

## Adoption examples

| Project | Trace to review |
| --- | --- |
| [OfferPlus](skills/openspec-duvet/references/adoption.md#offerplus) | Trace a theme preference to a remount test and see how [generated config](skills/openspec-duvet/references/adoption.md#generated-config-in-offerplus) avoids shared edits across features. |
| [TaxFront](skills/openspec-duvet/references/adoption.md#taxfront) | Follow an accepted saved-profile requirement through a component and a simulated account switch, with advisory reporting. |
