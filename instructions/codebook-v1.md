<!-- Released copy of the frozen codebook the coders read. Sections 1-7 are verbatim; edits for release are listed in the README (header and footer file names, the crosswalk column and section 8 to an unpublished slide deck). -->

# Codebook v1

Frozen with the study protocol. Coders read only this file and the signal record; they do not read the
related-work notes or the other coder's output.

## 1. Principle
Each signal is located by the OBJECT it observes (the family) and carries attributes. Code the object
the signal is about, not how someone might use it later.

## 2. Primary family (exactly one; or a does-not-fit code)
| Code | Object observed | Includes |
|---|---|---|
| EXE | Execution | traces and spans of the agent loop, tool calls, inter-agent messages and delegation, decision structure (chosen step, plan as structure), state deltas and harness events (retries, compaction, parser recovery) |
| CTX | Context and grounding | prompt and context content, retrieval queries and results, memory reads and writes, prompt-template identity |
| OUT | Outcomes | evaluation scores (any oracle), user feedback (explicit or implicit), business outcomes, drift measures, failure labels, evaluator provenance |
| ASR | Assurance | pre-release test cases and results, pinned baselines, replay fixtures, runtime assertions, verification steps (inside the agent or from outside) |
| RES | Resources | tokens, money, infrastructure metering, latency as a resource, waste, attribution by tenant, user or task |
| GATE | Gate decisions and oversight | guardrail results, permission pass or deny, human-in-the-loop pause or approval, each as a decision record; provenance and information-flow lineage |
| IDA | Identity and authority | acting principal, delegation chain, scope at time of use, access footprint (files, hosts, credentials used), capability inventory |
| HLT | Health symptoms | errors by status class, error rate, traffic and saturation analogues, service availability, aggregate counters |

Secondary family (at most one, optional): record it when a second family is a genuine fit. Using a
secondary family counts toward the overlap rate, so use it only when you could not choose between two.

## 3. Does-not-fit codes (use instead of forcing a family)
- NOFIT: observability-relevant but no family above describes the object. Describe the object in one line.
- AMBIG: two or more families fit equally; list them. (Prefer a secondary family when one is clearly primary.)
- OUTSCOPE: not an observation. Examples: a control that acts (cap, deny, block, stop) with no record of
  the act; configuration that is not emitted; pure business logic output.

## 4. Attributes (code every signal; use n/a only when truly not applicable)
- form: measure | event | trace | score | snapshot | graph | assertion | metadata
- granularity: step | run | session | population
- locus: agent | structure | platform | environment (the layer the signal observes; n/a for pure metadata)
- vantage: self-report | framework-hook | gateway | system-boundary | provider-side
  (how the signal is captured; "self-report" = the agent or its own code records it)
- timing: offline | online | both
- producer: runtime | backend | human
- version_identity: yes | no (the signal carries agent, model, prompt, tool or config version or identity)
- autonomy: none | goal-progress | termination | loop-stall | budget | plan | oversight-pause
  (the signals the autonomy axis names; independent of family)
- gate_mode: n/a | record | advise | enforce (for GATE signals and any record of an act: the mode of the
  control the signal reports on; `enforce` means the control can block, `record` means log only)
- act_record: yes | no (the signal records that an act (block, stop, deny, escalate) took place)

## 5. Decision rules (apply in order; cite the rule number in your rationale)
R1. Code the object observed. A token count is RES even if it is used to detect loops.
R2. Per-event error records (a failed tool call with its error) are EXE evidence. HLT is for aggregates:
    metrics instruments, rates, counters, availability. (Same rule as the earlier grep-probe study.)
R3. A control that acts is OUTSCOPE unless the framework also emits a record of the act (event, attribute,
    result field, exception with reason); then the record is a GATE signal with act_record = yes.
R4. Guardrail results, permission decisions and human approval pauses are GATE, whatever the concern.
    Do not use IDA for them. IDA is for who acted and with what authority, not for the decision outcome.
R5. Evaluation (scores, judges, feedback) is OUT. Test case definitions and regression baselines are ASR.
    A signal that is both (an evaluation run over a test set) is ASR if it is defined in the test set, OUT
    if it is a score on a response.
R6. Prompt or template identity is CTX with version_identity = yes; agent or model identity is IDA with
    version_identity = yes when it identifies a version.
R7. Session or conversation identifiers are granularity = session on whatever family the signal belongs to;
    they are not HLT.
R8. Latency of a call is RES when reported per call as a resource, HLT when aggregated (histogram, p95).
R9. If after R1 to R8 two families remain equal, use AMBIG or a secondary family; do not choose by guess.
R10. Never infer a signal that is not in the record. If the excerpt is insufficient, code AMBIG with
     "insufficient evidence" and say what is missing.

## 6. Output record per signal (JSON object, one line per signal)
`signal_id, framework, commit, kind, name, anchor, emission_mode` (from extraction, not coder-editable),
then coder fields: `family, family_secondary, nofit_reason, attributes{...}, rule_cited, confidence
(high|medium|low), rationale (one sentence)`.

## 7. Open design decisions (NOT decided in advance; flags let the alternatives be computed afterwards)
The coder codes under the defaults below and sets the flag so each alternative can be tabulated.
1. ASR as a family, or folded into OUT: default separate. Flag: asr_fold (computed from family = ASR).
2. Human-in-the-loop placement: default GATE. Flag: hitl = yes for any pause, approval or oversight signal.
3. Safety versus security: default one GATE family. Flag: concern = safety | security | privacy |
   compliance | none, for GATE signals and any signal about harm.
4. Boundary: default as stated in R3. Flag: act_record and gate_mode (above).
5. Cost as its own family: default RES. Flag: res_kind = usage | money | infrastructure | latency | other.
6. Version identity: default an attribute. Flag: version_identity (above); also record version_kind =
   agent | model | prompt | tool | config.
7. Evaluation inside observability: default OUT inside the taxonomy. Flag: producer (above) and
   eval_consumer = yes when the signal exists only to feed an evaluation process.

## 8. (omitted from this release)
Section 8 mapped the codes to the numbering of an earlier, unpublished slide deck; it does not affect coding.

FROZEN 2026-10-13 (with the study protocol)
