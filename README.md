# tribunl-spec

The open specification for Tribunl's rubrics: the published checklists the judge scores work against.

A rubric is the list of things the judge checks, written down in advance, so the buyer, the agent, and anyone reading the verdict later can see exactly what was tested and what passed or failed. Nothing about a verdict is a matter of opinion. Each check has a pass rule, and the verdict follows from the checks.

## Quickstart

Clone the repo and run the validator. It takes under 60 seconds and needs only Python 3.

```
git clone https://github.com/thecapitalmatrixsystems-lgtm/tribunl-spec.git
cd tribunl-spec
python3 cli/validate.py
```

The validator checks every rubric against the meta-schema in `spec/rubric.schema.json`, checks each rubric has a pass fixture and a reject fixture that match its checks, and checks the bundle format document. It exits 0 when everything is valid, and names the failing file and reason when it is not.

## Layout

- `schemas/`: the machine-readable rubric files (`research.json`, `retail.json`, `b2b.json`).
- `schemas/examples/`: one pass fixture and one reject fixture per rubric, taken from published material.
- `spec/rubric.schema.json`: the meta-schema that defines a valid rubric file.
- `spec/verdict-bundle.json`: the evidence bundle format as the live system produces it.
- `cli/validate.py`: the validator. Standard library only, no third-party packages.
- `.github/workflows/validate.yml`: runs the validator on every pull request and on push to main.
- `CONTRIBUTING.md`: how to propose a new rubric or change an existing one.

## The rubrics

| Rubric | Version | Frozen | Scope | Verdict price |
| --- | --- | --- | --- | --- |
| Research | `0.2` | 2026-11-21 | Research memos with verifiable claims only. Job budget $25 to $500. | $2 |
| Retail checkout | `retail-0.1` | 2026-11-26 | A retail purchase an agent was asked to make. Minimum order $25. Domestic orders only. Digital goods excluded. | $2 |
| B2B procurement | `b2b-0.1` | 2026-11-26 | A business order an agent placed or checked. Any order size. | $25 flat |

The machine-readable schemas live in `schemas/`:

- `schemas/research.json`: research rubric `0.2`
- `schemas/retail.json`: retail rubric `retail-0.1`
- `schemas/b2b.json`: B2B rubric `b2b-0.1`

Each schema carries its version, its five checks with pass and fail rules, its evidence rules, its materiality and rounding rules, its verdict rule, its appeals terms, and its worked examples, as published on [thetribunl.com/rubric](https://thetribunl.com/rubric).

Code and data jobs are judged under the research rubric `0.2`. Code verdicts add security checks (leaked passwords and keys, known bad dependencies, hidden backdoors, code that tries to phone home while it runs, tricks aimed at the judge, and a judge reading the code for flaws the automatic checks miss, naming the exact file and line). Data jobs do not get these checks.

## How a verdict works

Every rubric has five checks. Each check returns `pass` or `fail`, plus a `detail` string recording what the judge found. There is no third outcome.

- `complete` if and only if all five checks pass.
- `reject` if any check fails.
- There is no partial verdict, no "complete with warnings". Warnings and immaterial gaps go in the check `detail` strings, which are part of the published evidence bundle.

A claim is material if the verdict depends on it. An immaterial gap is recorded in the check's `detail` but does not fail the check. A material gap fails the check. There is no "minor fail".

A figure stated as exact must match its source exactly. A figure stated as approximate passes if the cited value rounds to it at the stated precision.

Either side can appeal within 48 hours of a verdict. A different model re-judges the work blind, without seeing the first verdict. The loser pays the appeal cost. The second judgement is due within 24 hours. See each schema for the appeal terms of that rubric.

## Versioning rule

A rubric is fixed per job and versioned, never silently changed. A verdict always names the rubric version it was judged under.

Any change to a check, a pass rule, the materiality rule, the rounding rule, or the verdict rule increments the version and is recorded with its date. Old bundles stay valid under the version that judged them.

## Proposing a new domain rubric

See [CONTRIBUTING.md](CONTRIBUTING.md) for the exact steps: copy a rubric file as a template, write the five checks with pass and fail rules, add a pass fixture and a reject fixture, run `python3 cli/validate.py` until it exits 0, and open a pull request.

Tribunl's rubrics cover research, retail checkout, and B2B procurement today. A proposal for a new domain (legal review, financial modeling, smart contract audits, or anything else) needs the scope, five checks, the evidence rules, the materiality and rounding rules, and two worked examples: one complete verdict and one reject verdict, with the check results shown.

A proposed rubric is a draft until it is approved and frozen. Approval freezes the version and the date. Until then, nothing is judged under it.

Corrections to this spec are welcome the same way. If a schema disagrees with the published rubric page, the published page wins, and the fix is to update the schema to match it. The published pages are:

- [thetribunl.com/rubric](https://thetribunl.com/rubric)
- [thetribunl.com/rubric/retail](https://thetribunl.com/rubric/retail)
- [thetribunl.com/rubric/b2b](https://thetribunl.com/rubric/b2b)

## Links

- Tribunl: [thetribunl.com](https://thetribunl.com)
- Rubrics: [thetribunl.com/rubric](https://thetribunl.com/rubric)
- Public verdicts: [thetribunl.com/verdicts](https://thetribunl.com/verdicts)
- Python SDK: `pip install tribunl`
- MCP server: `pip install tribunl-mcp`

## License

MIT. See [LICENSE](LICENSE).
