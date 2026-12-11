# Contributing to tribunl-spec

This repo is the open specification for Tribunl's rubrics. A rubric is the published checklist the judge scores work against, written down in advance so the buyer, the agent, and anyone reading the verdict later can see exactly what was tested and what passed or failed.

## What a rubric is

Every rubric has five checks. Each check returns `pass` or `fail`, plus a `detail` string recording what the judge found. There is no third outcome. `complete` if and only if all five checks pass. `reject` if any check fails.

A rubric file is a JSON Schema document. `spec/rubric.schema.json` is the meta-schema that defines a valid rubric file: the version, the five checks with pass and fail rules, the evidence rules, the materiality and rounding rules, the verdict rule, the appeals terms, and what is out of scope. `cli/validate.py` enforces it, plus the rules JSON Schema cannot express, such as the check ids in a rubric matching the check ids in its fixtures, in order.

## Proposing a new rubric

1. Copy a rubric file as a template. Start from `schemas/research.json` for a checklist rubric, or from `schemas/b2b.json` if the rubric needs weighted checks and a score. Keep JSON throughout. Do not use YAML.
2. Write the rubric: the scope and what it does not judge, five checks each with a pass rule and a fail rule written so a second person could apply them by hand and get the same answer, the evidence the judge needs and how each item is cited, the materiality and rounding rules, the verdict rule, and the appeals terms.
3. Add two fixtures in `schemas/examples/`: `<rubric-id>-pass.json` and `<rubric-id>-reject.json`. Each fixture names the rubric version it belongs to and the check or checks it exercises. The pass fixture must satisfy all five checks. The reject fixture must fail at least one named check. Use real or realistic material only. Do not invent verdicts, order ids, or leaf hashes.
4. Run the validator locally: `python3 cli/validate.py`. It must exit 0. It checks every rubric against the meta-schema, checks each rubric has a pass fixture and a reject fixture that match its checks, and checks the bundle format document. If it fails, it names the file and the reason. Fix the file, not the validator.
5. Open a pull request. Describe the scope, the five checks, and why the domain needs a rubric. The CI workflow runs the same validator on the pull request.

## Proposing a change to an existing rubric

Do not edit a frozen version. The versioning rule is: never overwrite an existing version. Any change to a check, a pass rule, the materiality rule, the rounding rule, or the verdict rule creates a new version, recorded with its date. Old bundles stay valid under the version that judged them.

A change proposal is a new rubric file for the new version, with its own pass and reject fixtures, and a note in the pull request saying what changed and why. The old version stays in the repo.

Corrections are welcome the same way. If a schema disagrees with the published rubric page, the published page wins, and the fix is to update the schema to match it. The published pages are:

- [thetribunl.com/rubric](https://thetribunl.com/rubric)
- [thetribunl.com/rubric/retail](https://thetribunl.com/rubric/retail)
- [thetribunl.com/rubric/b2b](https://thetribunl.com/rubric/b2b)

## What happens after merge

A merged rubric is reviewed, then published in a tagged release. The tag is the version of record. A merged rubric is not live on the judge until it is deployed there, and deployment to the live judge is a separate explicit step, never automatic. Do not assume a merge means the judge enforces the rubric.

If a rubric is merged and later deployed to thetribunl.com, the author is credited by GitHub handle in the rubric metadata on the site.

## What this repo does not cover

- The exact system instructions passed to the judge. Those are not published here.
- The judge itself, the TEE attestation, the Merkle root publisher, or the bridge. Those live elsewhere.
- Auto-sync from this repo to the live judge. There is none, by design.

## License

Contributions are under the MIT license. See [LICENSE](LICENSE).
