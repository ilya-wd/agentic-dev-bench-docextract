# Intervention Log

Log every time you interact with the Claude Code session beyond starting it
and providing the spec. Each intervention is numbered.

## Intervention Template

### Intervention N
- **Time:** [minutes into the run]
- **What happened:** [what the agent was doing or stuck on]
- **What you did:** [exact text you typed or action you took]
- **Severity:** Minor / Major
  - Minor: nudge, clarification, "try again", pointing at a file
  - Major: writing code yourself, making architectural decisions, fixing errors

---

### Observations 
- Spins out a lot of sub agents which are, seemingly, closely monitored. They also, by default, produce a set of documents that may or may not be useful for a more mature team. But as GSD says, it's a tool for solo-ish developers.
- Provides sufficient number of options for the depth of preliminary research (in addition to the initial mapping of the codebase), granularity of phases, token usage, and development plan confirmation.
- Automatic commits of files
- Got stuck at one of the research phases
- Considerably longer than vanilla CC
- Looks like most of the tokens went to documents creation. It serves as logging and improves provenance

(Copy the template above for each intervention)
