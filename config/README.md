# Configuration presets

Reusable component configurations are selected explicitly by experiments.
A preset supplies parameter values interpreted by the owning component; it does
not establish component compatibility or effective execution conditions.

Directories mirror the illustrative organization in `docs/specs/foundations/config.md`:

- `substrates/flatworld/` — FlatWorld topology families and finite geometry
- `substrates/obsfield/` — observation vocabulary and assignment presets
- `tasks/arena/` — Arena episode, budget, continuity and policy selections

Experiments record the effective settings, not merely a mutable preset filename.
