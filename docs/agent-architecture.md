# Agent Architecture

## Agent Roles

| Agent | Responsibility | Uses LLM? | Can call connectors? |
|---|---|---|---|
| `ResearchAgent` | Summarize lead/company context | Yes | No |
| `SalesAgent` | Qualify lead, produce score + recommendation | Yes | No |
| `CRMAgent` | Write qualified lead to CRM | No | Yes (HubSpot/Salesforce/GHL) |
| `EmailAgent` | Draft + send follow-up email | Yes (draft only) | Yes (Gmail) |
| `ReportingAgent` | Summarize run, notify team | No | Yes (Slack) |

## Shared State (`AgentContext`)

```python
@dataclass
class AgentContext:
    run_id: str
    input_data: dict
    results: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    requires_human_approval: bool = False
```

Each agent receives the full context, may read prior agents' `results`, and
returns an updated context. This is intentionally the same shape a LangGraph
`StateGraph` state object would take.

## Planning & Execution

There is no dynamic planning step (the pipeline order is fixed and explicit
in `orchestrator.py`) — this is a deliberate choice for a business-critical
workflow where predictability matters more than flexibility. The LLM decides
*content* (research summary, qualification score, email draft) but never
decides *which agent runs next* or *which tool gets called*.

## Human Approval / Handoff

```mermaid
sequenceDiagram
    participant N8N as n8n
    participant API as Hub API
    participant SA as SalesAgent
    participant Human as Reviewer
    participant CRM as CRMAgent

    N8N->>API: POST /pipelines/business-automation
    API->>SA: run(context)
    SA-->>API: score=88, requires_human_approval=true
    API-->>N8N: status=awaiting_approval
    N8N->>Human: Slack notification with summary
    Human->>API: POST /pipelines/{run_id}/approve {approved:true}
    API->>CRM: resume_after_approval(context)
    CRM-->>API: lead written to CRM
```

## LangGraph-Equivalent State Machine

The current sequential implementation (`orchestrator.py`) is intentionally
structured to be a drop-in replacement target for a `langgraph.StateGraph`:

```python
# Documented equivalent (not yet wired in) — same node functions, graph-managed control flow
from langgraph.graph import StateGraph, END

graph = StateGraph(AgentContext)
graph.add_node("research", ResearchAgent().safe_run)
graph.add_node("sales", SalesAgent().safe_run)
graph.add_node("crm", CRMAgent().safe_run)
graph.add_node("email", EmailAgent().safe_run)
graph.add_node("reporting", ReportingAgent().safe_run)

graph.set_entry_point("research")
graph.add_edge("research", "sales")
graph.add_conditional_edges(
    "sales",
    lambda ctx: "await_approval" if ctx.requires_human_approval else "crm",
    {"await_approval": END, "crm": "crm"},
)
graph.add_edge("crm", "email")
graph.add_edge("email", "reporting")
graph.add_edge("reporting", END)

pipeline = graph.compile()
```

Migrating to this would primarily add: built-in run persistence/checkpointing,
visual graph inspection, and native support for resuming from a paused node
(replacing the manual `resume_after_approval` function).

## Failure Handling

`BaseAgent.safe_run()` wraps every agent's `run()` in a try/except — a
failure in `ResearchAgent` (e.g. malformed LLM JSON) is caught, logged, and
appended to `context.errors`, and the pipeline continues to `SalesAgent` with
whatever partial `results` exist. This means a single LLM hiccup doesn't
abort the whole automation — it degrades gracefully and the failure is
visible in the Reporting Agent's summary.
