# Graph Engineering: Undercurrent Notes

Status: R&D notes. Graph engineering is an undercurrent of the desk, not a framework to force on everything. Only borrow what ports.

---

## 1. Two graphs, not one

The desk has two distinct graphs. Mixing them causes confusion.

1. **The data graph (pipeline DAG).** How a number gets from a source to a chart. Nodes are fetch, validate, transform, derive, store, and state steps. Edges are dependencies. This graph is deterministic and must be acyclic.
2. **The causal graph (state map).** How the economy and markets connect. Nodes are variables and states. Edges are causal claims with a type, sign, lag, and evidence. A causal diagram is acyclic in time: feedback loops are drawn as lagged edges in a time-unrolled graph (variable at t to variable at t+1), not as same-period cycles. The map view may draw a loop for readability, but the underlying edges carry lags and the identification reasoning runs on the unrolled graph. See docs/09 section 2.

The transmission map is a view of the causal graph. The provenance footer is a view of the data graph.

---

## 2. Data graph rules

- Every node is idempotent. Re-running it produces the same output for the same inputs and vintage.
- Every node records its inputs, code version, and output hash. That is lineage.
- Raw data is stored before transformation. Never overwrite raw with cleaned data.
- A failed fetch does not silently propagate. The node is marked failed, downstream nodes are marked stale, and the UI shows stale.
- Incremental recomputation: when a source updates, recompute only downstream nodes.
- Cycle detection on the pipeline. A cycle is a bug.
- The pipeline should run on a laptop with a scheduler, not a cluster. SQLite and Parquet are enough at this scale.

---

## 3. Causal graph rules

Every edge has:

- Source node and target node.
- Edge type: identity, causal, association, or hypothesis.
- Sign: positive or negative.
- Lag: none, short, medium, long, or unknown. Feedback edges carry an explicit lag in time units.
- Confidence: high, medium, low. Null for identity edges and for unestimated causal claims.
- Evidence: link to a definition, formula, chapter, claim card, or study.
- Trial: `trial_id` for any estimated edge.

Edge types:

- **Identity or accounting:** deterministic. Example: nominal yield = real yield + expected inflation + term premium; BoP identity; GDP = C + I + G + (X - M). These are not estimated.
- **Causal:** a claim about the effect of a well-defined intervention. Requires a claim card in `config/graph/claims/` with treatment, contrast, time zero, design, adjustment set, positivity check, and selection note. No card, no causal label. See docs/09 section 2.
- **Association:** estimated stable relationship, with no causal claim. Requires estimation window, sign, lag, stability check, and a trial row. Renders dotted. "Empirical" is retired as a single label.
- **Hypothesis:** plausible but unproven. Shown dashed. Never presented as fact.

The promotion test. An edge climbs the ladder only by passing tests, and can be demoted. Full tests are in docs/10 section 8.3.

- To leave `hypothesis`: a falsifiable prediction (if X moves by this much, Y should do that within h months), the observation that would count against it, and the date range when it can be tested.
- To become `association`: a pre-registered trial row; a specified estimand; vintage out-of-sample evaluation against a no-relationship benchmark (and the naive benchmark for forecast-type edges); stability across two sub-samples and after leaving out the most influential episode; a multiplicity count with a deflated threshold; a written confounder list; no causal language.
- To become `causal`: all of the above, plus a claim card, the design tests (consistency, time zero, exchangeability, positivity, selection, interference), and falsification checks (placebo date, negative control outcome, pre-trend, sensitivity to unmeasured confounding).
- Demotion: a failed out-of-sample check or a contradicted design assumption moves the edge down one rung. `promoted_at`, `promotion_ref`, and `demotion_note` record it. A demoted edge is not deleted; the trial row stays.
- A break is a regime boundary for edges too. An edge estimated across a structural break is not comparable unless the break is in the adjustment set or the sample is split. See docs/10 section 4.

Rules:

- Do not draw an edge you cannot type. An untyped arrow is decoration.
- Separate hard identities from soft claims visually.
- A causal edge cannot run backward in publication time: the cause's `published_at` must not be later than the effect's decision time.
- Selection is a node. Add `selection` nodes for data availability, sample restrictions, and vintage limits. Conditioning on availability can open a path.
- Adjustment sets contain only variables measured before treatment. Do not adjust for a mediator and call the result a total effect.
- A forward rate, a forward curve, or an FX forward is a break-even price, not an expected value. Do not draw an edge from "market expectations" unless a separate expectations measure exists. See docs/10 section 3.
- Cycles are allowed in the map view only as time-unrolled feedback loops, each labelled with its mechanism.
- Centrality is a thinking aid: which nodes have the most paths in and out. It is not a truth claim.
- Impact analysis: when a node changes state, list the downstream nodes and assets that are affected, with edge types.
- The graph is a map of claims, not proof. It must be easy to disagree with an edge.

---

## 4. Knowledge graph for definitions

Definitions are also nodes: concept, formula, variable, source, country, chart. Linking them gives:

- One definition per concept, reused across countries.
- Every variable traces to a concept and a source.
- Every chart traces to variables and transformations.
- A change in a definition shows every chart it affects.

This is a small ontology. Keep it small. If a concept does not help the user read the state, it does not belong.

---

## 5. What ports from graph engineering, and what does not

Ports:

- DAG pipelines with lineage and incremental recompute.
- Typed edges with evidence.
- Cycle detection and impact analysis.
- Content-addressed versions of data and definitions.
- Dependency tracking for provenance.

Does not port:

- Heavy graph databases. SQLite adjacency tables are enough.
- Graph neural networks or machine learning on the graph. Not now.
- Forced ontology of every economic concept. Start with what the desk shows.
- Visual graph layouts that look impressive but cannot be read.

---

## 6. Implementation shape (later, not now)

- Storage: SQLite for metadata, lineage, vintages, and graph edges. Parquet for time series.
- Pipeline: a small Python runner with a task table and dependency table.
- Graph: two tables, `nodes` and `edges`, with typed fields.
- UI: the transmission map reads nodes and edges; the provenance panel reads lineage.
- No graph database, no service mesh, no orchestration platform.

This is a design note. No code is written in Stage 0.
