<!-- Project-owned template. Copy to docs/features.md in an application repository and delete this line. -->
# Features

One row per user-facing feature of this product (Conductor ADR 0015). This file is also the
smoke list QA runs, on a top-level record after its milestone, on a labelled pull request and
before a release, so it stays short: the product's
core flows first. How a pass is run and recorded: `docs/qa.md` in Conductor.

- A pull request that adds or changes a feature adds or updates its row in the same pull
  request. A removed feature loses its row.
- Smoke steps are what a person does and sees in the running build, short enough to follow
  in a minute or two: numbered actions, then the expected result. No test names, no file
  paths.
- "Last QA pass" is the date of the newest QA pass that ran the row, with the record, pull
  request or release it ran on; `never` until one has.
- A fact that is not known is written `unknown`, never guessed.

| Feature | Smoke steps and expected result | Record and pull request | Last QA pass |
| --- | --- | --- | --- |
| <name a user would recognise> | 1. <action> 2. <action> Expected: <what the user sees> | #<record>, #<pull request> | <YYYY-MM-DD on #<pull request or release>, or never> |
