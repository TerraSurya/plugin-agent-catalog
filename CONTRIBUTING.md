# Contributing to `plugin-agent-catalog`

Thank you for contributing! All changes to `main` must go through a branch and Pull Request.

Keep shared application wrappers in `plugins/<id>/`. Independent runtimes, sidecars, and separate releases belong in their own owning repositories linked in [README.md](README.md). Changes to the Rust CLI, GUI, native builders, and authoring plugin belong in [TerraSurya/plugin-agent](https://github.com/TerraSurya/plugin-agent).

## 1. Branching & Fork Workflow

### External Contributors (Fork & Pull Request)

External contributors do not have direct push access to this repository or permission to set labels, milestones, or assignees.

1. **Discuss first** — Open an Issue or comment on an existing thread before proposing a new wrapper or structural change.
2. **Fork** `TerraSurya/plugin-agent-catalog` to your GitHub account, clone your fork, and add this repository as `upstream`:
   ```bash
   git clone https://github.com/<your-username>/plugin-agent-catalog.git
   cd plugin-agent-catalog
   git remote add upstream https://github.com/TerraSurya/plugin-agent-catalog.git
   ```
3. **Branch off latest `upstream/main`** using a descriptive prefix (`feat/`, `fix/`, `chore/`, `docs/`, `refactor/`).
4. **Verify locally** before pushing (see Section 2).
5. **Commit and push** to your fork (`origin`), then open a cross-repository Pull Request targeting `TerraSurya:main` (omit `--label` and `--assignee` — maintainers apply triage metadata during review):
   ```bash
   gh pr create --repo TerraSurya/plugin-agent-catalog --base main
   ```
6. **CI approval & review** — GitHub Actions workflows on pull requests from external forks wait for a maintainer to review the diff and click **Approve and run**. Maintainers merge with a merge commit once checks pass.

### Maintainers

1. Branch off latest `main` (`git checkout -b <prefix>/<short-description>`).
2. Run local verification, commit, and push to `origin`.
3. Open a PR targeting `main` and merge with a merge commit (`gh pr merge --merge`) once the `catalog` check passes.

## 2. Verification Before Opening a PR

Run from the catalog root using a trusted sibling checkout of `plugin-agent`:

```sh
export PA_BUILDERS_ROOT="$(cd ../plugin-agent && pwd -P)"
export PATH="$PA_BUILDERS_ROOT/target/debug:$PATH"
pa catalog --verify --builders-root "$PA_BUILDERS_ROOT"
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s platforms/codex/tests -v
```

- Never commit generated bundles, credentials, API keys, OAuth tokens, local host configs, or unapproved third-party source code.
- Preserve existing plugin IDs, MCP server keys, license notices, and runtime boundaries.
- Never vendor the OpenPLC server.

## 3. Contribution Licensing

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in `plugin-agent-catalog` by you, as defined in the Apache-2.0 license, shall be dual licensed under `MIT OR Apache-2.0`, without any additional terms or conditions.
