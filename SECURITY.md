# Security policy

FrugalAI is a set of local tools and recipes. Nothing here runs a public server, and no project needs a cloud call at
run time. Even so, a bug in the code can still cause harm (for example a path or file-handling flaw, or a page that
accepts a connection it should refuse), so please report it.

## What to report

- A flaw in the code under `code/` that could expose a user's files, recordings or form data.
- A way around the offline guard (`frugalai_common.netguard`) that lets a page reach the internet.
- A dependency with a known serious vulnerability that the pinned versions in `code/environment.yml` still use.
- Health content in `docs/` or a project that could mislead a user into treating the output as a diagnosis
  (see [docs/safety.md](docs/safety.md)).

## How to report

Use GitHub's private route: on the repository page open **Security**, then **Report a vulnerability**. Please do not
open a public issue for a security flaw until it is fixed. If the private form is not available, open a public issue
that says only "security contact needed" and no details, and a maintainer will reply with a private way to send them.

Include the project, the steps to reproduce, and what you expected to happen. Do not attach real personal data,
voice recordings of real people or real medical records.

## What to expect

Reports are read by a volunteer maintainer, so replies take days, not hours. A confirmed flaw is fixed in the
repository and noted in the project README. Credit is given if you want it.

## Supported versions

Only the current main branch is maintained.
