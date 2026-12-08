# Coder output: one JSON object per line, one line per signal, same order as the input file

```
{"signal_id": "P001",
 "family": "EXE|CTX|OUT|ASR|RES|GATE|IDA|HLT|NOFIT|AMBIG|OUTSCOPE",
 "family_secondary": "EXE|CTX|OUT|ASR|RES|GATE|IDA|HLT|null",
 "nofit_reason": "string, required when family is NOFIT or AMBIG (for AMBIG list the families that tie, or 'insufficient evidence: <what is missing>'), else null",
 "attributes": {
   "form": "measure|event|trace|score|snapshot|graph|assertion|metadata|n/a",
   "granularity": "step|run|session|population|n/a",
   "locus": "agent|structure|platform|environment|n/a",
   "vantage": "self-report|framework-hook|gateway|system-boundary|provider-side|n/a",
   "timing": "offline|online|both|n/a",
   "producer": "runtime|backend|human|n/a",
   "version_identity": "yes|no",
   "autonomy": "none|goal-progress|termination|loop-stall|budget|plan|oversight-pause",
   "gate_mode": "n/a|record|advise|enforce",
   "act_record": "yes|no"},
 "flags": {
   "hitl": "yes|no",
   "concern": "safety|security|privacy|compliance|none",
   "res_kind": "usage|money|infrastructure|latency|other|n/a",
   "version_kind": "agent|model|prompt|tool|config|n/a",
   "eval_consumer": "yes|no"},
 "rule_cited": "R1 .. R10 (the deciding rule; a list is allowed)",
 "confidence": "high|medium|low",
 "rationale": "one sentence"}
```
