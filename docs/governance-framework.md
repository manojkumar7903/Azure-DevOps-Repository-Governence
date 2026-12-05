# Governance Framework

V1.0 evaluates the repository default branch.

| Rule | Weight | PASS | FAIL | NEEDS_REVIEW |
|---|---:|---|---|---|
| Default branch exists | 30 | Default branch is available | Default branch is missing | Retrieval is unavailable |
| Default branch protection | 30 | Blocking protection is enabled | No blocking protection is enabled | Policy data is unavailable |
| Minimum reviewers | 25 | Minimum is at least 2 | Minimum is lower or missing | Reviewer data is unavailable |
| Build validation | 20 | Enabled build validation exists | Build validation is missing | Policy data is unavailable |
| Policy bypass permissions | 25 | No unrestricted bypass is detected | Not applicable in V1.0 | Bypass configuration is unavailable |

A NEEDS_REVIEW result never implies compliance. The total score uses only applicable rules successfully evaluated, and the result is marked provisional while unknown information remains.
