# EHP — Specification architecture and navigation

## Purpose

EHP is a research ecosystem for relational memory, cognitive maps, spatial navigation and prospective reasoning. It combines reusable computational mechanisms, scientific models, tasks and reproducible experiments to investigate how acquired knowledge supports prediction and reasoning.

EHP maintains its scientific and technical specifications as cohesive documents under `specs/`. Each document owns an identifiable responsibility and defines only the project-specific knowledge necessary for that responsibility. Established scientific formulations, external libraries and standards are referenced rather than unnecessarily reproduced.

Two complementary views organize this collection: Floorplan provides a semantic map for architectural exploration and selective context retrieval; MkDocs provides a coherent human-oriented reading structure. Neither introduces a competing source of scientific or technical authority.

## EHP specification responsibilities

The specification describes theg scientific responsibilities and their composition, not merely the repository directory structure.

| Responsibility          | Purpose in EHP                                                                          | Examples                                                           |
| ----------------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| Substrate               | Produce scientific information with declared guarantees.                                | DagFlow, Dungeon, ObsField, FlatWorld                              |
| Task                    | Define a scientific problem, information access and evaluation.                         | Arena, RouteBind, Prospect, MazeHard                               |
| Task–model binding      | Establish scientific correspondence between a task and model without redefining either. | Arena–TEM, Arena–TEM-t, Prospect–RCMM                              |
| Scientific model        | Define a scientific formulation, composition, state and behavior.                       | TEM, TEM-t, HRM-ACT, HRM-RL, RCMM                                  |
| Computational mechanism | Define independently meaningful and potentially reusable computation.                   | Associative memory, positional recurrence, hierarchical recurrence |
| Learning procedure      | Coordinate objectives, feedback, credit assignment, state effects and updates.          | Predictive learning, controller learning                           |
| Experiment              | Compose components and define reproducible scientific investigations.                   | `arena-tem`, `arena-tem-t`, `mazehard-hrm`, `prospect-rcmm`        |

Shared information contracts, configuration rules, interoperability, evaluation and reproducibility principles support these responsibilities. The examples describe planned scope; they do not establish implementation status or acceptance of open scientific choices.

The planned repository separates reusable capabilities in `packages/ehp-sn` from concrete research formulations and bindings in `packages/ehp-research`. Experiments compose these capabilities rather than redefine them. Reusable settings belong to `config/`, while `data/` holds scientific data and retained artifacts according to their respective specifications.

## Complementary views

![EHP semantic navigation and human-oriented reading structure](assets/specification-views.svg)

| Perspective       | Floorplan                                           | MkDocs                           |
| ----------------- | --------------------------------------------------- | -------------------------------- |
| Primary purpose   | Semantic navigation                                 | Human comprehension              |
| Organization      | Relational graph                                    | Hierarchical navigation          |
| Navigation        | Explicit scientific and architectural relationships | Topics and reading progression   |
| Context retrieval | Selective and responsibility-oriented               | Progressive and subject-oriented |
| Structure         | Non-linear                                          | Structured and ordered           |

For example, the TEM specification participates in relationships with reusable computational mechanisms, the Arena–TEM binding, the `arena-tem` experiment and external scientific references. Floorplan exposes the relevant semantic neighborhood. MkDocs places the TEM document in a reading structure that helps a researcher understand its foundations, formulation and role in EHP.

The figure is illustrative; the actual semantic relationships and navigation hierarchy are defined by the project artifacts.

## Separation of concerns

| Element                      | Responsibility                                                                                               |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Specification allocation     | Identify the internal specification documents that EHP needs.                                                |
| Specification responsibility | Define the scope, boundaries and expected coverage of each document.                                         |
| `specs/`                     | Authoritative EHP-specific scientific and technical knowledge.                                               |
| `floorplan/`                 | Represent meaningful objects, relationships and knowledge references using Floorplan.                        |
| `mkdocs.yml`                 | Define the human-oriented specification navigation through its `nav` configuration.                          |
| `references/`                | Provide supporting scientific and technical references, without duplicating external authorities.            |
| Native artifacts             | Express concrete configuration, schemas, implementation and other project data in their appropriate formats. |

A semantic object is not automatically a specification document. A specification may define several independently identifiable contracts or mechanisms. External dependencies such as PyTorch and NetworkX can remain referenceable graph objects without requiring dedicated EHP specifications. Likewise, a TOML preset is a native configuration artifact, not a reason to create a duplicate Markdown specification.

EHP retains authority over its selected profiles, assumptions, usage boundaries, scientific semantics and acceptance criteria. External authorities retain ownership of their established knowledge.

## Human-oriented information architecture

MkDocs' native navigation configuration defines how the modular EHP specification is presented as a coherent body of knowledge. The aim is to help researchers and reviewers progressively understand the project, while providing direct access to specific subjects.

The reading structure should introduce EHP's purpose and scientific foundations before specialized formulations; group contracts, substrates, tasks, mechanisms, models, learning procedures, bindings and investigations according to their conceptual relationships; and make shared constraints, evaluation and reproducibility information easy to locate.

These are organizing principles, not a prescribed directory hierarchy or final navigation tree. Determine the actual groupings and reading order from the allocated documents and their established responsibilities. Do not mechanically mirror package layout, Floorplan nodes or the order in which the software is implemented.

The `nav` section of `mkdocs.yml` provides the human-readable outline. It refers to the same Markdown documents that Floorplan links to. It can guide physical file organization where that improves maintainability, but it does not determine scientific ownership or graph relationships.

## Maintaining the specification architecture

During the initial decomposition, the files under `temp/` provide the semantic inventory, relationship definitions, specification allocation and assigned responsibilities. They are planning inputs, not replacements for the definitive specifications. Specification placeholders preserve assigned responsibilities until their scientific and technical content is developed.

Maintain a single authoritative definition of each EHP-specific concept. Keep the Floorplan representation aligned with established semantic relationships and use the native Floorplan schemas and workflow; report unsupported relationships rather than forcing misleading representations. Keep MkDocs navigation aligned with the actual specification paths and human reading requirements.

The result is a maintainable specification collection supporting both agent-oriented context retrieval and human comprehension without duplicating normative content.

## Quickstart

Run the following commands from the EHP repository root. The EHP specification documents, Floorplan architecture and MkDocs navigation must already be prepared, or be created through their respective authoring workflows. Neither rendering process resolves specification content.

### 1. Floorplan — generate and explore the semantic architecture

Floorplan requires Node.js 18 or newer and an installed Floorplan skill. Check Node.js with:

```bash
node --version
```

If the skill is not yet available, follow the [Floorplan installation guide](https://github.com/haydenschmitty/floorplan/blob/main/docs/getting-started.md) for your agent. Use the existing project installation when available.

**Generate the planned map.** Invoke the Floorplan skill in the EHP repository. Use `specs/` and the allocation, responsibility and relationship definitions as its inputs. During the initial setup, the planning inputs are `temp/semantic-inventory.md`, `temp/semantic-relationship.md`, `temp/specification-allocation.md` and `temp/specification-responsibility.md`. Once the specifications are developed, use their authoritative content to maintain the map. Use the blueprint workflow for planned architecture; do not infer implementation from specification placeholders.

When `floorplan/plan.json` and `floorplan/architecture.json` have been prepared for the native blueprint workflow, the corresponding validation and build commands are:

```bash
node "<floorplan-skill-directory>/scripts/plan.mjs" .
node "<floorplan-skill-directory>/scripts/build.mjs" .
```

Replace `<floorplan-skill-directory>` with the actual installed skill directory containing `SKILL.md` and `scripts/`. If the project uses an adapted workflow, follow its documented build procedure instead. The native blueprint workflow produces the rendered graph and HTML viewer from the authored architecture and plan.

**Open the generated map.** Open `floorplan/index.html` directly in a browser, or start Floorplan's generated local server:

```bash
node floorplan/serve.mjs
```

Open <http://127.0.0.1:4378>. The server enables interactive agent-backed features when supported by the installed agent; the standalone HTML viewer does not require the server for basic navigation.

Stop the server with:

```bash
node floorplan/serve.mjs --stop
```

**Update the map.** After changing the authored architecture or blueprint, use the installed skill's refresh workflow:

```bash
node "<floorplan-skill-directory>/scripts/refresh.mjs" .
```

Do not manually edit generated `graph.json` or `index.html`. Preserve the specification-oriented representation and check reported validation issues. Upstream Floorplan normally ignores its output directory in Git; any decision to version authored architecture files is a project-specific policy, not part of this quickstart.

### 2. MkDocs — preview and build the human-readable specification

Use EHP's Python environment (Python 3.11 or newer for `mkdocs-extrafiles`) and existing documentation dependencies. The EHP `mkdocs.yml` selects Material for MkDocs (`theme.name: material`) and the `extrafiles` plugin. Both must be installed; base MkDocs alone is insufficient.

Install the known required documentation packages in the active virtual environment:

```bash
python -m pip install mkdocs-material mkdocs-extrafiles
```

Material for MkDocs installs MkDocs as a dependency. The `mkdocs-extrafiles` plugin allows files outside `docs_dir` to participate in the documentation build without maintaining duplicate source files. Preserve the existing `extrafiles` configuration and its source/destination mappings.

For reproducible installation, declare both packages in the repository's existing documentation or development dependency group and retain its lockfile. If the project is managed with `uv`, use the following instead of the manual installation (adapt the group to the existing project convention):

```bash
uv add --dev mkdocs-material mkdocs-extrafiles
```

With a uv-managed environment, run the MkDocs commands below using `uv run mkdocs` in place of `mkdocs`.

The existing `mkdocs.yml` must identify the specification source directory, select the installed theme, configure its plugins and define the human-oriented `nav` hierarchy. For example, the theme setting remains:

```yaml
docs_dir: specs
theme:
  name: material
```

Keep the existing `plugins` section, including the configured `extrafiles` entries. Check the complete configuration for any other required third-party plugins and declare their packages in the same dependency group. The two packages above address the known requirements, not a verified inventory of every plugin in EHP.

**Troubleshooting.**

| Message                                    | Resolution                                                                                         |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| `Unrecognised theme name: 'material'`      | Install `mkdocs-material` in the environment running MkDocs.                                       |
| `The "extrafiles" plugin is not installed` | Install `mkdocs-extrafiles` in the same environment. Do not remove the plugin to bypass the error. |
| Material for MkDocs end-of-life notice     | This is a maintenance warning, not the cause of the missing-plugin configuration error.            |

**Material for MkDocs maintenance status.** Critical fixes and security updates continue until May 5, 2027, when Material for MkDocs reaches end of life. Zensical is its maintained successor. Retain the current EHP MkDocs workflow for now; evaluate migration separately, verifying navigation, external-file inclusion, links, assets and all configured plugins before switching. Do not assume that `extrafiles` or other Python plugins work unchanged with Zensical. See the [official maintenance announcement](https://zensical.org/upcoming-changes/) and [migration guide](https://zensical.org/docs/compatibility/mkdocs/migration/).

Keep the actual navigation entries aligned with the existing specification documents. Navigation paths are relative to `docs_dir`. Do not create a second collection of Markdown files simply to publish the specification.

**Preview the specification.**

```bash
mkdocs serve
```

Open <http://127.0.0.1:8000>. MkDocs normally rebuilds the preview as source files change. Stop the development server with `Ctrl+C`.

**Validate and build the specification.**

```bash
mkdocs build --strict
```

The static site is written to the configured `site_dir` (default: `site/`). Strict mode treats build warnings as errors. Review any reported problems, including invalid navigation targets or links, without inventing specification content to make the build pass.

If the repository uses a differently named configuration file, select it explicitly with `-f` for both commands. Do not initialize a new MkDocs project over an existing specification collection.

### 3. Maintenance workflow

1. Update the relevant authoritative document under `specs/` when EHP scientific or technical content changes.
2. Update `floorplan/architecture.json` when EHP semantic objects or relationships change, then regenerate the map.
3. Update the `nav` section of `mkdocs.yml` when the human reading organization or specification paths change, then validate the build.

A successful render confirms that the relevant tooling can build its representation; it does not establish scientific correctness, semantic coverage or specification acceptance.

## Tool references

- [Floorplan — getting started](https://github.com/haydenschmitty/floorplan/blob/main/docs/getting-started.md)
- [Floorplan — skill workflow](https://github.com/haydenschmitty/floorplan/blob/main/skills/floorplan/SKILL.md)
- [Material for MkDocs — installation](https://squidfunk.github.io/mkdocs-material/getting-started/)
- [mkdocs-extrafiles — installation and configuration](https://pypi.org/project/mkdocs-extrafiles/)
- [Zensical — migration from MkDocs](https://zensical.org/docs/compatibility/mkdocs/migration/)
- [MkDocs — getting started](https://www.mkdocs.org/getting-started/)
- [MkDocs — configuration](https://www.mkdocs.org/user-guide/configuration/)
- [MkDocs — command-line interface](https://www.mkdocs.org/user-guide/cli/)
