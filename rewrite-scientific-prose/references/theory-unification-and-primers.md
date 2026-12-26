# Multi-era theory unification and cold-reader primers

## Contents

- [When to apply this playbook](#when-to-apply-this-playbook)
- [Multi-era framing and symbol rectification](#multi-era-framing-and-symbol-rectification)
- [Semantic geometric notation without parables or register soup](#semantic-geometric-notation-without-parables-or-register-soup)
- [Explaining a foundational target theory honestly](#explaining-a-foundational-target-theory-honestly)
- [Sign, invariance and collective-operator discipline](#sign-invariance-and-collective-operator-discipline)
- [Companion primer and canonical reference architecture](#companion-primer-and-canonical-reference-architecture)

## When to apply this playbook

Use this reference alongside the core `rewrite-scientific-prose` workflow whenever the task goes beyond line-editing a single self-contained manuscript to:

- unify a **multi-paper or multi-era theoretical/mathematical research corpus** into a coherent account for technically capable readers arriving cold;
- author a **human-readable scientific or mathematical-physics primer** paired with a formal canonical reference; or
- exposit how a proposed geometric, algebraic or microscopic model **explains or recovers a foundational target theory** (such as quantum mechanics, statistical mechanics, gauge kinematics or continuum hydrodynamics) without overselling relocated postulates.

## Multi-era framing and symbol rectification

In long-running theoretical programs, core shorthands (such as a group product `G^N`, a dimension `N`, a connection `W`, a complex structure `J`, or adjectives like *"marked"* and *"bare"*) frequently mutate across research waves (`W51`). A cold reader who encounters two eras' shorthands without an explicit bridge cannot tell whether they denote the same model, a quotient/bundle extension, or an unbridged sibling construction.

Before drafting, build a **Framing & Symbol Rectification Table** across the corpus and surface a concise version directly in the exposition:

| Framing or notation | What the base symbols count or denote | Exact mathematical space & dimension | Relation to the active canonical model |
| --- | --- | --- | --- |
| Earlier particle-indexed stage | `N` counts particles placed in one copy of `G` | `G^N` or relational quotient `G_{\mathrm{diag}}\backslash G^N \cong G^{N-1}` | Historical fixed-particle-number framing; superseded when particles become localized excitations of a fixed medium |
| Sibling continuum or effective stage | `G` is a different Lie group (e.g. different step length or signature) | Central product `G^{[N]}` gluing `N` subsystem phase fibers | Separate exploratory track; state explicitly when no coarse-graining or homomorphism derives it from the microscopic model |
| Bare cell product and bare central quotient | `N` counts spatial lattice cells carrying internal fiber `G` | Raw product `G^N` vs. bare central quotient `G^{[N]} = G^N / K_0` | Intermediate kinematic step: fuses `N` local phase circles into one shared circle, but omits relative inter-cell bond strains |
| Active physical configuration bundle | `N` spatial cells + discrete bond defects + matter occupations | Decorated bundle `\mathcal Q_N` fibered over the shared circle while retaining all `N - 1` relative strains | Canonical state space; exhibit the actual source-supported relationship to `G^{[N]}` (e.g. a bundle projection, a positive-dimensional fiber/product extension restoring `\mathbb R^{N-1}` modulo a finite cover, or record explicitly when no equivalence exists) |

Never paper over an era shift by calling two distinct spaces "essentially the same." Show the exact quotient, bundle restoration or missing physical map between them.

## Semantic geometric notation without parables or register soup

Efforts to make dense mathematical theories readable commonly fail in two opposite ways (`W52`):

1. **Literary parable and riddle drift:** Replacing equations and state-space definitions with extended allegories, unnamed metaphors or coy rhetorical questions (*"four photographs"*, *"two stars"*, *"turning hands"*) hides what the state space is, what operator acts on it, and which claims are proved theorems versus modeling postulates.
2. **Code-register index soup and subscript collisions:** Copying zero-based simulation array indices (`E_0, \dots, E_{d-1}`, *"register 17"*, *"slot 4"*) directly into prose forces the reader to memorize a lookup table and obscures elementary vector, matrix, quaternion or tensor identities. Conversely, switching carelessly to lettered subspaces can create subscript collisions when the same symbol denotes both a `k`-dimensional subspace and its `k`-th basis axis.

Apply three notation rules together:

- **State the arena and ontology plainly on page one:** Name the base state space (and spatial domain or internal fiber/algebra when applicable), what exists at one instant, and what evolves before introducing specialized calculations. Use concrete physical analogies (such as parallel parking or rolling without slipping to motivate a Lie bracket as net displacement per unit loop area) to illuminate an explicit formula, never to hide it.
- **Separate subspaces from basis generators typographically:** Use distinct font families—such as calligraphic symbols (`\mathcal A_4 \oplus \mathcal B_3 \oplus \mathcal C_8 \oplus \mathcal Z_3`) for graded subspaces labeled by their dimension and italic/roman symbols (`A_0,\dots,A_3`, `B_1,B_2,B_3`, `Z_1,Z_2,Z_3`) for individual basis generators—so a 3-dimensional center `\mathcal Z_3` never collides visually with its third basis generator `Z_3`.
- **Provide one code-register bridge table when the corpus includes indexed simulation scripts:** Express brackets and dynamics in invariant geometric operations (inner products, cross products, projections), and when simulation scripts use flat array indices `0..d-1`, place a single compact table mapping the geometric generators to those indices so readers can inspect code without polluting prose equations.

## Explaining a foundational target theory honestly

When a work claims to *"explain"* or *"derive"* a foundational theory `T` from deeper geometry or mechanics, skeptical readers immediately test for **postulate relocation** (`W53`): did the construction deduce `T` from simpler principles, or merely restate `T`'s axioms in bundle language?

Build the explanation as an ordered **Causal & No-Go Ladder**, giving each structural pillar of `T` four explicit parts:

1. **Why simpler local or classical alternatives fail (no-go control):** State the concrete operational gate or theorem that rules out naive realizations (for example, why cell-local waves lack Cauchy initial-data dimension / tensor-product rank for multi-body entanglement or double-click bistable detectors, why undecorated contractible fibers collapse localized defects, why bare central quotients erase relative bond energies, or why uncompensated trajectory backreaction breaks either wave superposition or marginal no-signalling). Keep general analytical theorems distinct from numerical witnesses evaluated in reduced testbeds (`W50`).
2. **The geometric or compositional step:** Introduce the exact structure that overcomes that obstruction (e.g., central-circle fusion forcing equal character descent and complex tensor products over one shared complex structure `J^2 = -I`; compact fiber single-valuedness enforcing integer vortex circulation; commutator-area integration pairing conjugate variations; faint uncoupled spectator composability forcing linearity and zero second-order wave inertia; impulse calibration fixing phase-to-amplitude Fisher stiffness).
3. **Explicit premises of the deduction:** State the regularity, differentiability-at-zero, energy-offset invariance, calibration or boundary conditions required for that deduction to hold—and name known mathematical evasions (such as non-differentiable logarithmic terms at zero amplitude).
4. **Honest Postulate Provenance Ledger:** Close the synthesis with an explicit ledger classifying every ingredient of the theory into three disjoint buckets:
   - **Eliminated (deduced):** Independent axioms of `T` replaced by theorems of the stated geometry and measure.
   - **Weakened (conditionally derived):** Laws derived within a broader class once explicit symmetry, spectator-independence, microcanonical-budget or impulse-calibration conditions are imposed.
   - **Retained (postulated or selected):** Physical inputs still supplied rather than derived from classical mechanics (such as existence of the configuration-space field, orientation/numerical scale of the action constant, initial equilibrium measure, minimal-activity jump selection against divergence-free current ambiguity, or engineered lattice couplings).

## Sign, invariance and collective-operator discipline

Translating derivations from code scripts into unified geometric prose introduces four recurring mathematical sign and operator traps (`W54`). Audit every rewritten equation explicitly for:

1. **Symplectic quarter-turn and oscillator lock signs:** For an orthogonal complex structure `J^2 = -I` (`J^\top = -J`) commuting with symmetric `K = K^\top`, fix the definition of the complex map (e.g. `\Psi = (F - i J F)/\sqrt 2` with `J F \mapsto i\Psi`), the canonical equations (`\dot F = K P, \dot P = -K F`), the oscillator action `I_{\mathrm{osc}} = \tfrac12(\|F\|^2 + \|P\|^2)`, and the signed charge (`Q = -\langle P, J F\rangle` so `I_{\mathrm{osc}} - Q = \tfrac12\|P + J F\|^2`), and verify that the locked branch (`P = -J F`, not `+J F`) yields `i\dot\Psi = K\Psi` with the intended forward sign. Distinguish dynamical conservation of wrong-way errors (`\|P + J F\|`), canonical fixed-temperature dilution across modes, and microcanonical fixed-energy concentration.
2. **Left- vs. right-invariant group derivatives under gauge/deck relifts:** When discrete relifts act on the **left** (`u_i \mapsto h_i u_i`), operators in the physical Hamiltonian must use **left-invariant** vector fields defined by differentiating **right** group translations (`\left.\frac{d}{ds}\right|_0 f(u_i \exp(s E_I))`). Never call a right-translation derivative "right-invariant."
3. **Oriented plaquette and return-leg signs:** When computing lattice curls around oriented coordinate planes `(xy, yz, zx)`, track whether a displaced defect sits on a forward leg or a reversed return leg before taking Lie brackets and spin projections.
4. **Collective fiber derivatives vs. single-site partial derivatives:** On an `N`-site configuration space with site coordinates `z_1,\dots,z_N`, collective sum `\Theta = \sum_{i=1}^N z_i`, and mean-zero relative coordinates `\mathbf v = \Pi\mathbf z` (`v_k = z_k - \Theta/N`, distinguished cleanly from relift-invariant bond coordinates `\mathbf u_{\mathrm{rel}} = \mathbf v + \text{offset}`), the chain rule gives `\partial_{z_i} = \partial_\Theta + \sum_k(\delta_{ik} - 1/N)\partial_{v_k}`. Only the **collective sum** `Z = \sum_{i=1}^N \partial_{z_i} = N\partial_\Theta` annihilates relative bond strains `\mathbf v`, so on normalizable wavepackets restricted to a single collective `\Theta`-harmonic (`\partial_\Theta^2 A = -\lambda^2 A`) one has `(N^{-1} Z)^2 A = -\lambda^2 A`; imposing `\partial_{z_i}^2 A = -\lambda^2 A` on each site individually would freeze `\mathbf v` and destroy `L^2(\mathbb R^{N-1})` normalizability.

## Companion primer and canonical reference architecture

When a research program spans both foundational concepts and intricate multi-regime estimates, forcing everything into one file produces either a bloated primer or an under-specified technical reference. Pair two complementary documents with clean division of labor:

- **Cold-reader primer (`UNDERSTANDING-*.md`):** Narrative-free, direct conceptual and mathematical walkthrough (`~250–350` lines) motivated from first principles, teaching the state space or geometry, the foundational explanation ladder, key mechanisms or stability regimes supported by the corpus (such as bound excitations or coupling windows when present), and the open walls.
- **Theorem-and-regime technical papers (`CANONICAL-*.md` and focused companion papers):** Complete self-contained equations, cross-corpus notation dictionaries, code-register bridge tables, regime-by-regime theorem ledgers, and detailed proofs.
- **Respecting immutable hash-pinned predecessors:** In repositories where downstream verification scripts cryptographically pin the SHA-256 digest of an existing canonical paper or report, **never mutate the pinned file** in place. Keep the pinned artifact byte-identical and publish new unifications or operator clarifications in a standalone companion paper plus unpinned front-door primers and navigation guides.
