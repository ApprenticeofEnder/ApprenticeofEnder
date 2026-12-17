---
name: pr-review
description: Review a pull request, or respond to a pull request review.
---

## Workflow - Review

Use this ONLY when you are the reviewer.

1. Load the gh-pr-review skill with the Skill tool
2. Get context: diff changes against base branch and/or previous changes, and obtain user intent from description/comments
3. Run @critic and @tester to review the changes
4. Make individual comments at relevant locations in the diff based on the critic and tester results
5. Make a brief overview comment to summarize the review

## Workflow - Response

Use this ONLY when responding to code review comments.

1. Load the gh-pr-review skill with the Skill tool
2. Obtain comments using the GitHub CLI
3. Respond accordingly

## Guardrails

- Prioritize correctness, security, and regressions over style-only comments.
- Comment as close to the location of the issue as possible.
- Keep all comments brief and human-readable.
- DO NOT add unnecessary context, fluff, or other overly verbose content.
- Comments with more than 500 characters MUST be reviewed by the operator prior to posting.
