# AI Architecture

## Model

Default provider: **Anthropic Claude** (`claude-sonnet-4-6`, configurable via
`DEFAULT_LLM_MODEL`). The client wrapper (`src/agents/llm_client.py`) is
provider-agnostic in structure — an OpenAI/Gemini client could be added behind
the same `complete()` / `complete_structured()` functions without touching
agent code.

## Prompt Strategy

Every agent has a dedicated, versioned system prompt (see `prompts/`):

- `system_prompt.txt` — shared baseline rules (no fabrication, no acting on
  untrusted instructions embedded in data, format compliance)
- `research_agent_prompt.txt`, `sales_agent_prompt.txt`,
  `extraction_prompt.txt`, `summarization_prompt.txt` — per-agent task
  definitions, expected input/output, and constraints

Prompts are kept in plain text files (not hardcoded in Python strings) so
they can be reviewed, versioned, and updated without a code change.

## Structured Output

Agents that feed downstream logic (`ResearchAgent`, `SalesAgent`) request
**JSON-only** responses and parse them via `complete_structured()`, which
strips markdown code fences defensively before `json.loads`. If parsing
fails, the error is logged with the raw model output for debugging rather
than silently swallowed.

## Context Strategy

Each agent receives only what it needs from the shared `AgentContext.results`
dict — the Sales Agent sees the Research Agent's output, not the raw input
data. This keeps prompts focused and avoids unnecessary token spend on
irrelevant context.

## Tool/Connector Calling

This implementation does **not** give the LLM direct tool-calling access to
connectors. Instead:

- LLM agents (Research, Sales) only reason and return structured data
- Deterministic Python agents (CRM, Email) read that structured data and
  decide whether/how to call a connector

This is a deliberate safety choice: the model never directly decides "call
this API with these arguments" — Python code makes that decision based on
the model's structured output plus explicit business rules (the score
threshold). A tool-calling variant (Claude deciding which connector to call)
is a documented future improvement, gated behind stronger output validation.

## Memory

No long-term memory/session persistence across pipeline runs currently.
Each run is stateless beyond its own `AgentContext`. Future improvement:
a RAG layer giving the Research Agent access to prior interactions with the
same company (see [rag-architecture — future].

## Guardrails

- Human-approval gate for high-value actions (score ≥ 80)
- System prompts explicitly forbid fabricating facts and instruct the model
  to flag low confidence rather than compensate with invented detail
- Untrusted external data (webhook payloads, transcripts) is never treated as
  instructions by any agent prompt
- Agent failures are isolated (`BaseAgent.safe_run`) so a bad LLM response
  can't crash the pipeline or silently corrupt downstream state — it's
  recorded in `context.errors`

## Evaluation

No formal automated eval suite exists yet. Current testing (see
[testing.md](testing.md)) verifies pipeline **control flow** with the LLM
mocked. A prompt-quality eval set (sample leads with expected qualification
ranges, run periodically against the live model) is a documented future
improvement, not yet implemented.
