# Agent & Model Routing (GPT-6.2 Sol Compatibility & Advisers)

## Agent and Model Routing

Inspect the runtime's exposed model catalog, spawn schema, and concurrency
limit once. Record unavailable facts as unknown; do not change global config.
The preferred execution mode is **GPT-6.2 Sol only**: use the exact model ID
`gpt-6.2-sol` for every delegated worker, finalizer, adviser, support agent, and
independent reviewer. Adjust effort for the task instead of switching models.
Do not automatically route to Astra, Terra, Luna, or an older Sol model.
Explicit user model/effort choices and required repository reviewer identities
override this preference; record any deviation rather than silently relabeling it.

Prefer `gpt-6.2-sol` for the coordinator when the session model can be selected.
Keep the current coordinator and its effective supported effort; never spawn a
replacement coordinator or edit global config to enforce the preference. If it
uses another model, record that retained-session exception while keeping new
delegation on `gpt-6.2-sol`.

| Role | Preferred route when available | Use for |
| --- | --- | --- |
| Coordinator and final gate | `gpt-6.2-sol`, current supported effort | Graph, integration, blockers, and merge-authority decisions; retain an existing session as described above. |
| Complex implementation or specialist | `gpt-6.2-sol`, `high` | Ambiguous multi-file work, architecture, persistence/concurrency, security, or disputed evidence. |
| Routine implementation | `gpt-6.2-sol`, `medium` | A bounded issue with a clear contract, focused tests, and its fix loop. |
| PR finalization owner | `gpt-6.2-sol`, `medium` | One mature PR's mutable review/CI repair loop; use `high` for a demonstrated correctness, concurrency, or security risk. |
| Post-execution cleanup | `gpt-6.2-sol`, `medium` | A bounded batch of released worktrees and disposable generated outputs; sole owner of assigned deletion paths. |
| Fast support | `gpt-6.2-sol`, `low` | A substantial independent inventory or triage task that saves elapsed time. |
| Independent review or adviser | `gpt-6.2-sol`, `high` | A mature high-risk candidate or disputed finding, read-only in fresh context. Required reviewer identity is governed by repo policy. |

If `gpt-6.2-sol` is unavailable or cannot be selected, execute locally and record
the actual route. Do not silently spawn a different model. The internal or mock
subagent fallback below may satisfy the default internal review gate; an explicit
requirement for a separately independent reviewer still needs that reviewer.

### GPT-6.2 Sol Compatibility

- Supported API efforts are `low`, `medium`, `high`, `xhigh`, and `max`;
  `none` and `minimal` are unsupported. Use `low` for a fresh task that needs
  minimum reasoning. Preserve explicit supported effort choices; record any
  required adjustment from an unsupported effort.
- Set worker effort explicitly using the role table. The API defaults to
  `medium`, while the checked Codex catalog defaults to `low`; inspect the
  actual client rather than assuming its default matches the API.
- Use `xhigh` or `max` only for a named unresolved difficulty. `ultra` is a
  Codex runtime option only when exposed, not a documented API effort; use it
  only when explicitly requested, without waiving the concurrency/depth budget.
- Use the runtime's actual context and compaction limits, which may be smaller
  than the model's advertised API context. Keep assignment context bounded and
  recover durable graph state after compaction.
- API-backed tooling requires Responses for tool calling; Chat Completions
  does not support tools for this model. This skill uses exposed Codex
  collaboration tools; API multi-agent support does not grant recursive
  delegation, extra slots, or unsupported spawn flags.

Use actual tool fields: this collaboration runtime exposes `model` and
`reasoning_effort`; custom-agent config may use `model_reasoning_effort`.
Here, request `model="gpt-6.2-sol"`, the role's `reasoning_effort`, and
`fork_turns="none"` or supported bounded history, supplying the task context.
Full-history forks inherit model/effort and cannot take overrides here; use
them only when the parent already has the intended model and effort.
A model name in the prompt alone does not select it. An independent reviewer
gets fresh context, the exact candidate, requirements, and raw evidence,
without the implementer's conclusions.
Record requested versus actual routing only when observable. Never invent model
selection, async flags, lifecycle tools, or capacity that the harness lacks.

Delegate a whole packet or bounded intra-node slice with a clear outcome,
ownership boundary, base SHA, prerequisites, non-goals, required evidence, stop
conditions, time box, handoff format, and integration owner. Use an isolated
worktree per writer and serialize only actual shared contract/conflict surfaces.
Use additional slots only for ready independent work within the execution budget.

If subagent tools are unavailable or no task has a safe delegation boundary,
execute locally and record why. Do not pretend work was delegated.

### Bounded GPT-6.2 Sol Advisers

Use `gpt-6.2-sol` at `high` as a read-only adviser, not a shadow implementer:

- At ticket start, use at most one roughly ten-minute consultation only when
  architecture, persistence, concurrency, security, benchmark semantics, or a
  consequential unknown could change the design. Ask one concrete question.
- If the same material blocker category survives two coherent repair batches
  or repair heads, stop before a third micro-fix loop and ask the adviser one
  concrete root-cause or architecture question. Include both failed approaches
  and raw evidence.
- After the first coherent performance candidate fails a hard gate, consult
  the adviser once when the measured result contradicts the proposed mechanism,
  suggests work happened at the wrong stack boundary, or leaves the next
  causal experiment unclear. Provide the workload entrypoint, active counters,
  logical-versus-physical operation counts, and retained artifacts. This is a
  stack diagnosis, not permission for another implementation.
- The coordinator owns the decision and records whether the advice was used.
  No consultation is required when the issue is already well specified.

