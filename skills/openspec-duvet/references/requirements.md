# Check tracked requirements

## Before editing

Confirm the intended scope, tool versions and blocking policy. In a clean checkout of the base revision, run the project's config generator if applicable, strict OpenSpec validation and the checker below. Preserve findings and compare the current selection against project policy. A missing registration can evade both CLIs. For a new adoption, agree on a reviewed inventory before relying on change detection.

[The lowercase experiment](https://github.com/Fission-AI/OpenSpec/issues/2200#issuecomment-8110140283) changes `MUST` to `must` in both the spec and its two citations. Strict Duvet 0.4.2 passes with zero requirements. OpenSpec 2.4.2 strict validation flags that English example, but neither a keyword elsewhere in the section nor a passing report proves extraction of the intended sentence.

## Authoring policy

BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) updated by [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html)) assigns special meanings only in uppercase. Ordinary language can still be normative.

- MUST, SHALL and REQUIRED express necessity. MUST NOT and SHALL NOT prohibit.
- SHOULD and RECOMMENDED allow justified exceptions. SHOULD NOT and NOT RECOMMENDED advise against behavior.
- MAY and OPTIONAL allow a choice.

For this workflow, require a standalone uppercase MUST or SHALL in each tracked requirement body. This narrower choice is local policy. Ask about ambiguous intent. Never bulk-capitalize, promote a recommendation, or turn a permission into an obligation to satisfy tooling. Keep a testable obligation together with its scenarios and check each clause when a sentence combines several duties.

For the default schema, merge these [project rules](https://github.com/Fission-AI/OpenSpec/blob/main/docs/customization.md) into `openspec/config.yaml` if adopting the policy. Check the schema's actual artifact IDs first. Rules guide generation. CI enforces checks.

```yaml
rules:
  specs:
    - Give each tracked Requirement a stable title and a body with MUST or SHALL, including NOT for prohibitions. Preserve intended strength and ask about ambiguity.
    - Put concrete WHEN and THEN cases under Scenario headings.
  tasks:
    - Verify strict OpenSpec validation, tracked bodies and fresh Duvet extraction. Review inventory changes.
    - Update implementation and test citations, check both roles and run behavioral tests.
```

## Run from a project root

Set `skill` to the installed skill directory. Use Python 3.11+ and a trusted [Duvet 0.4.2](https://github.com/awslabs/duvet/blob/v0.4.2/duvet/src/extract.rs) executable on PATH, or supply its absolute path with `--duvet`. Pin at installation with `cargo install --locked --version '=0.4.2' duvet`. The CLI has no version flag. Verify the Cargo install record. No Python packages or global skill installation are needed.

```sh
skill="$PWD/.agents/skills/openspec-duvet"
check="$skill/scripts/check_requirements.py"
# Generate .duvet/config.toml first if the project owns a generator.
openspec validate --all --strict
python3 -I "$check"
# Focused authoring before registration, without Duvet
python3 -I "$check" --lint-only --spec openspec/specs/pagination/spec.md
```

From elsewhere add `--root /path/to/project`. Config, spec and baseline paths are project-relative. The default reads local OpenSpec `[[specification]]` sources from `.duvet/config.toml`. Use `--config path/to/config.toml` for another selection file or repeat `--spec` to **replace** config selection. Explicit selection does not check registration. Keep accepted-only pilots narrow. For projects tracking all active deltas, independently compare discovery to config after generation and sync.

| Local source | Checked sections |
| --- | --- |
| `openspec/specs/<capability>/spec.md` | `## Requirements` |
| `openspec/changes/<change>/specs/<capability>/spec.md` | `## ADDED Requirements` and `## MODIFIED Requirements` |

Use ordinary Markdown headings and UTF-8. Archives and unrelated sources in config are skipped. Removal/rename-only deltas contribute no obligations. For a deliberately empty pilot, explicitly document the skip in CI and review the previous inventory before retiring it.

Each run copies each selected active Markdown file into a new temporary directory, invokes `duvet extract -f markdown -o out` on its relative path and parses the generated TOML. No project outputs are read or cleared. The checker compares target path and fragment filename, exact section title, level and whitespace-normalized quote spans covering individual keywords. A compound quote can cover multiple keywords at the strongest level. Reports can also extract keywords outside the checked bodies.

- Exit 0 means no blocking findings. Warnings flag mixed/lowercase words and multiple keywords for review.
- Exit 1 means a missing mandatory body keyword, missing extraction (including zero quotes), or inventory difference. `--advisory` reports these and exits 0.
- Exit 2 means the check could not run reliably, including invalid inputs, empty scope, missing tools, failed extraction or malformed output. Advisory keeps these errors visible. `--lint-only` explicitly skips extraction and cannot compare inventories.

The parser targets standard `### Requirement:` bodies up to the next heading. It masks common examples, block quotes, fences, inline code, quoted strings and HTML comments. It is not a full Markdown or natural-language parser. Prefer simple headings, standalone keywords with spaces even in non-English text, and separate sentences. Review unusual markup, duplicates, quoted prose and wrapped examples manually. Explicit ID attributes and triple apostrophes are rejected before extraction because Duvet uses IDs as filenames and literal TOML strings.

## Review inventory changes

```sh
candidate=$(mktemp)
python3 -I "$check" --print-inventory > "$candidate"
# After initial review and adoption
diff -u .duvet/requirements.jsonl "$candidate"
python3 -I "$check" --baseline .duvet/requirements.jsonl
```

Use a fresh candidate path every time. Inspect the exit code and stderr first. Output can be partial when there are findings. Each sorted JSON line contains the extracted target (including fragment), title, level and normalized quote. Compare complete sets, including additions. Equal totals can conceal a lost clause, weaker strength or a different target. Without a baseline, a deleted requirement or an unregistered file may go unnoticed.

For initial adoption, review against the intended scope and commit the agreed records as `.duvet/requirements.jsonl`. For later changes, require an explanation for every removed, moved or weakened obligation. Verify the accepted replacement and both citation roles after sync or archive. Document approved scope exceptions in tracked project inputs and review their tests. Manually update only agreed records, then rerun comparison. Never redirect into the expected file or refresh it automatically in CI. Protect changes to the inventory, checker and selection inputs through review.

## CI

Vendor the single script unchanged with its source commit and SHA-256, or fetch from a full commit SHA and verify its digest before use. Use read-only, unprivileged PR jobs without secrets. Keep command arguments fixed, avoid interpolating PR text into shell, review generated paths and config, and run reports in disposable checkouts. Include the checker, baseline, generator inputs, specs and all code/test roots in triggers.

After generation and strict OpenSpec validation, run the applicable pair below in separate steps and run the project's behavioral tests independently. Use the actual vendored path. For the [snapshot caveat](../SKILL.md#verify-independently) keep any expected snapshot comparison separate and disable snapshot output in the scratch config for strict coverage.

```sh
# Blocking
python3 -I scripts/check_requirements.py --baseline .duvet/requirements.jsonl
duvet report --ci --require-citations --require-tests
```

```sh
# Advisory, with disposable report and snapshot paths
python3 -I scripts/check_requirements.py --advisory --baseline .duvet/requirements.jsonl
duvet report --ci=false
```

Inspect implementation and test links separately. Publish advisory findings and report failures according to existing policy. Avoid blanket success fallbacks. Record skipped steps, including missing baselines, and keep expected Duvet snapshots separate from the extraction inventory.
