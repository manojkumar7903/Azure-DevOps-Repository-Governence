# Governance Framework

V1.0 evaluates the repository default branch.

| Rule | Weight | PASS | FAIL | NEEDS_REVIEW |
|---|---:|---|---|---|
| Default branch exists | 30 | Default branch is available | Default branch is missing | Retrieval is unavailable |
| Default branch protection | 30 | Blocking protection is enabled | No blocking protection is enabled | Policy data is unavailable |
| Minimum reviewers | 25 | Minimum is at least 1 and creator votes do not count | Reviewer count is zero or creator self-approval counts | Reviewer data is unavailable |
| Build validation | 20 | Enabled build validation exists | Build validation is missing | Policy data is unavailable |
| Policy bypass and force push | 25 | Restrictions are explicitly confirmed | Force push or policy bypass is permitted | Permissions or policy configuration is unavailable |

A NEEDS_REVIEW result never implies compliance. The total score uses only applicable rules successfully evaluated, and the result is marked provisional while unknown information remains.
