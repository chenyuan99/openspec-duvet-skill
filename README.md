# OpenSpec + Duvet

Trace an [OpenSpec](https://github.com/Fission-AI/OpenSpec) requirement to the code that implements it and the test that checks it. The [openspec-duvet skill](skills/openspec-duvet/SKILL.md) helps agents adopt [AWS Duvet](https://github.com/awslabs/duvet), review coverage and repair citations when specs change.

## Install

From the project root with Node.js, npm and Git available, run

```sh
npx skills add chenyuan99/openspec-duvet-skill
```

Choose your agent and project scope if prompted. For Codex, look for `.agents/skills/openspec-duvet/SKILL.md`. Start a new session to pick up the skill.

The skill supplies instructions and an example. For the checks below, use Node.js 22.20.0 or newer and Rust 1.88+ with Cargo. Prefer the project's pinned tools. To reproduce the example with the tested versions, put `duvet` on your PATH and run OpenSpec through npx.

```sh
cargo install duvet --version 0.4.2 --locked
```

## Try it

From this checkout, copy the [pagination example](skills/openspec-duvet/assets/example) to a temporary directory. For a Codex installation, use `.agents/skills/openspec-duvet/assets/example` as the copy source instead.

```sh
demo=$(mktemp -d)
cp -R skills/openspec-duvet/assets/example/. "$demo/"
cd "$demo"
npx --yes @fission-ai/openspec@2.4.2 validate --all --strict
node --test pages.test.mjs
duvet report --ci --require-citations --require-tests
```

Expect one valid spec, two passing tests and a Duvet report at `.duvet/reports/report.html`. Inspect the page count requirement for both links.

In the temporary copy, remove only the `//=` and `//#` lines in `pages.test.mjs`. Rerun the tests and report. The tests still pass, while Duvet exits with **Citation missing test**. Conversely, changing `Math.ceil` to `Math.floor` with citations intact breaks the partial-page test while traceability still passes.

## Example prompts

- “Use openspec-duvet to add traceability for one accepted requirement in this project. Show me which scenarios have tests.”
- “Audit the changed spec with openspec-duvet. Find stale quotes or targets after the archive and report uncovered behavior.”

## Adoption examples

| Project | Trace to review |
| --- | --- |
| [OfferPlus](skills/openspec-duvet/references/adoption.md#offerplus) | Follow a proposed theme preference through browser storage and a remount test, with strict citation checks. |
| [TaxFront](skills/openspec-duvet/references/adoption.md#taxfront) | Follow an accepted saved-profile requirement through a component and a simulated account switch, with advisory reporting. |
