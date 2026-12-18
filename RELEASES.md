# Releases

Tribunl: https://thetribunl.com
Public verdicts: https://thetribunl.com/verdicts

Tagged releases name the exact checklist files, versions, check counts, availability, and content hashes they contain. A tag is a point-in-time spec snapshot. It does not rewrite older verdicts.

## Draft release notes: spec-2026-12-18

Tribunl spec sync to production, 2026-12-18.

- Repo is source of truth. Website and API mirror tagged files and hashes.
- Added current house checklists: core, research alias, retail, b2b, exec reference-only.
- Added five trib-agents house reference checklists with exact checks, counts, versions, and content hashes.
- Corrected check-count claims. Counts vary by checklist.
- Stated materiality judgment plainly and how it is controlled.
- Added independence and security docs.
- Validator remains Python standard library only and runs in CI.

Checklist hashes are listed in `schemas/manifest.json` and README.
