# Plugin Agent application catalog

This repository contains eight application wrappers with 19 build profiles. The [core repository](https://github.com/TerraSurya/plugin-agent) provides the Rust CLI, Cockpit, authoring plugin and native validators. Each source includes its own target metadata. The catalog does not require a copy of the platform builders.

| Application | Antigravity | Codex local | ChatGPT web | OpenCode | Claude Code |
| --- | --- | --- | --- | --- | --- |
| [Colab](plugins/colab/) | CLI | CLI | [Google MCP and OAuth](plugins/colab/variants/chatgpt-web/files/README.md) | CLI | CLI |
| [OpenPLC & Factory I/O](plugins/openplc-factoryio/files/README.md) | Native integration | Inspection | — | Inspection | Inspection |
| [GitHub](plugins/github/files/README.md) | Remote MCP and gh | Remote MCP and gh | — | Remote MCP and gh | — |
| [ArtCraft](#artcraft-in-antigravity) | Five apps | FigCraft | FigCraft | — | — |

## Build and verify

Start with sibling checkouts named `plugin-agent` and `plugin-agent-catalog`. Run these commands from the catalog root. Use a trusted core revision such as [7e16721](https://github.com/TerraSurya/plugin-agent/commit/7e167211ac8e151ac892d562e3dacb4f94964280) for the CLI and validators together. The v0.5.0 binary predates external validator selection.

```sh
export PA_BUILDERS_ROOT="$(cd ../plugin-agent && pwd -P)"
(cd "$PA_BUILDERS_ROOT" && cargo build --locked -p pa-cli)
export PATH="$PA_BUILDERS_ROOT/target/debug:$PATH"
pa catalog --verify --builders-root "$PA_BUILDERS_ROOT"
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s platforms/codex/tests -v
pa build-all --output-root dist/plugins
```

The tests check contracts, all 19 strict profiles, launcher boundaries and the generated Codex marketplace. The optional OpenPLC round trip uses a locally compiled server selected with `OPENPLC_FACTORYIO_SOURCE`. Keep it outside the catalog. The [setup guide](plugins/openplc-factoryio/files/README.md) explains the source and runtime restrictions. No server source, credentials or compiled runtime are shipped.

## Snapshot artifacts

Each successful check produces `catalog-assets` for the checked-out commit. The snapshot name is `plugin-agent-catalog-<full-commit>.tar.gz`. Each wrapper retains its own `plugin-source.json` version in `inventory.json`. Verify `COMMIT_SHA` against the build revision and run `sha256sum --check --strict SHA256SUMS` before extracting. PR builds use the test merge commit. The extracted `plugins/<target>/` directories contain generated packages, including the hidden Codex marketplace. The archive also contains both licenses.

To reproduce a snapshot from a clean checkout, use the pinned core CLI from CI and run `bash tools/package.sh /path/to/new-output` from this root. The script requires GNU tar and a new destination. Keep local customizations, credentials and runtimes outside the source tree. The optional native checkouts, core authoring plugin and OpenPLC server stay outside the snapshot. CI creates temporary artifacts only. Publication needs separate approval.

## Native projects

Two optional Antigravity projects own their runtimes, tests, licenses and installation instructions. Use their linked READMEs to install them. The catalog only indexes these sources. `pa build-all` continues to produce the 19 wrapper profiles.

| Project at the tested revision | Optional checkout below the catalog root | Manifest directory | MCP keys |
| --- | --- | --- | --- |
| [Zotero Cite](https://github.com/TerraSurya/zotero-cite/tree/49ae8a4c43763b85db37a2c0c79452c43f3c82b7) | `platforms/antigravity/zotero-cite` | `.` | `core`, `zotero` |
| [Orchestra Platform](https://github.com/TerraSurya/orchestra-platform/tree/d8128ce57b69df6e647a25c1db768642303c4513) | `platforms/antigravity/orchestra-platform` | `plugin/` | `mcp` |

For a combined inventory, check out the linked revisions at the ignored paths above in a fresh catalog clone. Use the CLI and `PA_BUILDERS_ROOT` from the build instructions. Run the following from that clone.

```sh
inventory="$(mktemp)"
pa --json catalog --verify --builders-root "$PA_BUILDERS_ROOT" > "$inventory"
python3 tests/check_native.py "$inventory"
```

The combined inventory has ten applications. Keep native environments and generated installs separate. For Orchestra, render the template from its permanent checkout. Update both the links and CI revisions when advancing a native dependency.

## Upgrade and rollback

The application sources and tests originate from [Plugin Agent at 3f490e1](https://github.com/TerraSurya/plugin-agent/tree/3f490e129fa2815e779c33e47e53b7466f3faeb6/plugins). Keep your old checkout and profile settings until you verify the replacement. Use this repository as the working directory for application builds and the core checkout for authoring. IDs, server keys and generated package paths stay the same.

Codex identifies both generated marketplaces as `plugin-agent`. To keep the authoring plugin and the four application entries together, build this catalog into a fresh directory as above. Then run the following from the catalog root before registering that directory once.

```sh
output="$PWD/dist/plugins"
(cd "$PA_BUILDERS_ROOT" && pa build plugin-agent --target codex-local --output-root "$output")
codex plugin marketplace add "$output/codex-local"
```

Check existing registrations first. If already registered, update the location of that marketplace. Rebuild in a fresh output directory for each upgrade. To roll back, restore the previous checkout, CLI, registrations and saved settings. Keep only one active source per plugin ID.

## Licensing

The wrappers are dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE). External services and separately installed software retain their own terms. Follow the [upstream maintenance guide](https://github.com/TerraSurya/plugin-agent/blob/main/docs/upstream-maintenance.md) before changing a dependency.

## ArtCraft in Antigravity

Pick the standalone package matching the document type you are editing. All packages run against locally installed CLIs.

| Package | Antigravity Display Name | Skills | Use Case |
| --- | --- | --- | --- |
| `artcraft-wordcraft` | PA - ArtCraft - WordCraft | `artcraft-wordcraft`, `wordcraft-document-craft`, `wordcraft-review-and-redline` | DOCX, styles, tables, redline/mail-merge, page rendering |
| `artcraft-deckcraft` | PA - ArtCraft - DeckCraft | `artcraft-deckcraft`, `deckcraft-slide-design` | PPTX, decks, masters/themes, animations/transitions, slide rendering |
| `artcraft-pdfcraft` | PA - ArtCraft - PDFCraft | `artcraft-pdfcraft`, `pdfcraft-redaction-and-compliance`, `pdfcraft-forms-ocr-and-batch` | PDF, verified redaction, PDF/A & PDF/UA, forms, OCR, batch ops |
| `artcraft-gridcraft` | PA - ArtCraft - GridCraft | `artcraft-gridcraft`, `gridcraft-modeling-and-formulas`, `gridcraft-analysis-and-charts` | XLSX, CSV, dynamic formulas, tables, pivots/charts, print layout |
| `artcraft-figcraft` | PA - ArtCraft - FigCraft | `artcraft-figcraft` | FIG, FigCraft, design systems, auto layout, prototypes, code handoff |

Example Antigravity installation from the repo root:

```bash
pa build artcraft-wordcraft --target antigravity
agy plugin install ./dist/plugins/antigravity/artcraft-wordcraft
```

Enable each installed package under **Customizations → Installed** and configure **Read folder** and **Write folder** as absolute paths to existing directories. When migrating from `artcraft-suite`, copy folder settings into the standalone packages and disable the old suite to prevent duplicate MCP registrations.

Tested CLI versions: WordCraft 0.21.0, DeckCraft 0.20.0, PDFCraft 0.23.2, GridCraft 0.20.0, and FigCraft 0.21.0. FigCraft runs `figcraft-cli mcp --when-closed headless` so calls attach to a running FigCraft Desktop window when *Preferences › AI agents* is enabled and otherwise fall back to headless mode. `artcraft-figcraft` also supports `codex-local` and `chatgpt-web`. GridCraft requires Linux and Bubblewrap (`/input` maps the read root, `/output` maps the write root). [Antigravity plugin docs](https://antigravity.google/docs/build-plugins/#mcp-servers) · [GridCraft CLI docs](https://github.com/storytold/gridcraft/blob/main/docs/cli.md)
