# Contributing to tribunl-spec

Tribunl: https://thetribunl.com
Public verdicts: https://thetribunl.com/verdicts

This repo is the source of truth for checklist versions recorded here. The website and API mirror tagged files and content hashes.

## Propose a checklist

1. Copy a file in `schemas/` as a template.
2. Write scope, purpose, evidence expected, and 3 to 12 checks. Each check needs id, description, evidence, and a rule with pass and fail conditions a second reader can apply.
3. State materiality and rounding treatment when figures or claims matter.
4. Add synthetic pass and reject fixtures in `schemas/examples/`. Label them synthetic. Do not invent live verdicts, order ids, or leaf hashes.
5. Add the checklist to `schemas/manifest.json` with version, check count, availability, and content hash once published.
6. Run `python3 cli/validate.py` until it exits 0.
7. Open a pull request describing scope, checks, and why the domain needs a checklist.

## Change an existing checklist

Do not edit a frozen version in place. Create a new version file, keep the old version, add fixtures, update the manifest, and explain the change. Corrections that only fix documentation must say so and must not change checks, rules, hashes, or history.

## After merge

Merge is not deployment. A checklist is live only when the live API and website mirror the tagged file and hash. Publishing is not endorsement by Tribunl.

## License

Contributions are MIT for repo code and docs. Checklist text should state its license in the checklist file.
