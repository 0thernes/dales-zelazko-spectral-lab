# Dales–Żelazko research repository

Keep every mathematical statement tied to an exact object, field, norm, side of multiplication and notion of generation. Track algebraic generation and norm closure separately. Attribute published results and identify each new argument's hypotheses, proof and remaining uncertainty. Use examples to test a proposed inference and name the precise statement they test.

## Working tree

The referee report in `audit/` follows the supplied manuscript by page. The proofs in `research/` give assumptions and conclusions. The commands in `tools/` reproduce finite checks. The project README indexes the deliverables and the evidence.

Run the finite verifier from the project root with `python tools/verify.py`. Verify the generated agent context with `python tools/agent_context.py --check`. After editing this file or the supplied build standard, regenerate it with `python tools/agent_context.py`.

## Evidence and maintenance

Record the distinction between published theorem, paper proof, independently checked finite calculation, and open conjecture for each claim. Quote the smallest piece of an outside source needed for a finding. A failed proof step warrants a correction to that step. The full conjecture requires its own proof. Report an outside-person replication only when another person has actually completed it.

Use the owner's [build standard](docs/build-standard.md). Authorized GitHub changes go straight to main. CI reports each push. Keep checks informational, omit local hooks, signing requirements, PR tooling and auto-generated dependency PRs. Prefer small reproducible changes. Classify each finding once as a bug, error, issue, problem, concern, dilemma, conflict, gap, hole or blindspot, using the standard's definitions. The owner's explicit instructions take precedence.
