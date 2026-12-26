# Application catalog

Work on a feature branch and submit a pull request. Keep plugin sources in `plugins/<id>/`. Preserve IDs, MCP keys, notices and runtime boundaries. Keep generated bundles, credentials, external runtimes and local host configuration outside Git. Never vendor the OpenPLC server.

Use the verification commands in [README.md](README.md). Select a trusted Plugin Agent checkout for validators. The CLI, native builders and authoring plugin are maintained in [Plugin Agent](https://github.com/TerraSurya/plugin-agent).

Shared wrappers belong here. For independent runtimes, sidecars or separate releases, link the owning project in the README and pin its verified commit in catalog CI. Check out native projects only for integration tests. Keep private work local and third-party code at its source unless redistribution is authorized.
