# Contributing to AI Calling Agent

## Before starting

Use your own GitHub account with two-factor authentication. Organization developers work on topic branches. If you lack write access, use a fork for agreed changes. Never request a shared login. Review [security reporting](SECURITY.md) and the [code of conduct](CODE_OF_CONDUCT.md).

Agree on a single change with a maintainer. For an existing issue, check the assignee and linked pull requests, claim it once and state your acceptance test. If you cannot assign yourself, ask a maintainer. For initial setup without an issue, agree on a short scope and include it in the PR. Do not invent an issue number.

## Get a clean checkout

Install Git. The following commands use Bash or Git Bash and assume organization write access. Run the first two only for a fresh checkout.

```bash
git clone https://github.com/ai-calling-agent/ai-calling-agent.git
cd ai-calling-agent
git status --short --branch
git switch main
git pull --ff-only origin main
git switch -c docs/clarify-demo-modes
```

Use a unique branch such as `feat/42-import-preview` for numbered work or `docs/clarify-demo-modes` for agreed setup. The names are examples. Fork contributors clone their fork, add the original as upstream and branch from the updated upstream main. Preserve local edits before switching branches.

## Check the change

There is no app install step yet. For documentation, preview Markdown, open changed links, read the rendered tables and check that examples are synthetic. Stage only the intended files. For example, after editing the README:

```bash
git add -- README.md
git diff --cached --check
git diff --cached
git commit -m "docs: clarify demo modes"
git push -u origin HEAD
```

Before requesting review, run these checks from the repository root in Bash. Install the [pinned Gitleaks CLI](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) for your platform and verify its release checksum. The secret scan reads committed history. Review uncommitted content separately before committing.

```bash
(
  set -eu
  test -s README.md
  grep -Eq '^\*[[:space:]]+@' .github/CODEOWNERS
  git diff --check "$(git hash-object -w -t tree /dev/null)" HEAD
  if git ls-files | grep -Eq '(^|/)\.env($|\.(local|production|development|test|staging)$)'; then
    echo "Remove tracked environment files."
    exit 1
  fi
  gitleaks git --redact --exit-code 1 .
)
```

## Review and merge

- Open a draft PR against `main`. Use the [template](.github/pull_request_template.md). Reference a real issue when one exists. Describe user impact, evidence, risks and anything untested.
- Request review from the [code owner](.github/CODEOWNERS). Reviewers check the diff, reproduce the stated test and look for new permissions, data exposure, hidden costs or unintended external calls.
- Address requested changes on the same branch. Resolve discussions after fixes and request fresh approval after new commits. Share only redacted results.
- Both `ci` and `gitleaks` must pass on the current revision. A queued job has not passed. Check the job log and runner status before retrying. Do not bypass either check.
- Normally, one code-owner approval and resolved conversations are required. Organization owners have a PR-only exception for the review rule. Keep it exceptional and document the reason. Merge by squash. Never push directly to main.
- After merge, confirm the files and both checks on main. Record the result on the PR and update linked work. There is no automated deployment yet.

If blocked, leave a handoff with the branch, latest commit, tests run, remaining work and the decision needed. Keep the branch available for the next contributor.
