# PRD: AI Investment Committee – Agent Console

| | |
|---|---|
| Status | v2, replaces the earlier backend-first PRD |
| Date | 2026-12-30 |
| Goal | A live, polished demo for the Atlan "AI Native Builder – Frontend" application, shipped quickly |
| Stack | React, Vite, TypeScript · Python 3.14, LangChain 1.7, LangGraph 1.3, Groq · SEC data |

## 1. What we are building

**A web console that lets you watch AI agents work, check every claim they make, and approve or reject the result.**

The agents are a small investment committee. Two analysts read a company's SEC figures at the same time, and a chair combines their views into one recommendation: is this company worth researching further?

The console is the product. The committee is what runs inside it.

**Main demo, in under a minute:** open the link, press play, watch two agents work side by side, click a claim, and see the exact calculation and SEC filing behind it. Then approve or reject.

### Why this fits the role

| The role asks for | Where the project shows it |
|---|---|
| React and TypeScript interfaces for agents | The whole console |
| Tracing a failure to its cause | Claim → calculation → filing, plus the tool-call timeline |
| Designing for failure and human takeover | Failed-agent state, disagreement state, approve and reject |
| Evals tied to agent versions | Step 5 |
| Public work | Live link, repository and README |

## 2. Scope

| Version | Contains | Steps |
|---|---|---|
| **Ship 1** | One analyst, one company, replayed run, deployed | 0–2 |
| **Ship 2 (v1)** | Two parallel analysts, chair, three companies, live runs on your machine | 3–4 |
| **Ship 3** | Evals and version comparison | 5 |
| Later | MCP server, public live runs, more analysts, debate | – |

**Not in v1:** stock prices, valuation, BUY/SELL ratings, news, RAG, chat, logins, a database, or banks and insurers.

Leaving out prices is deliberate. Yahoo's data is for personal use only, which does not suit a public site.

### Rules that keep it quick

1. **Deploy after step 2**, before learning anything about multi-agent systems.
2. The public site only **replays saved runs**. It needs no server or API key, and costs nothing per visit.
3. If a step drags, cut features from it. Do not add a new tool to fix it.
4. New ideas go under "Later".

## 3. The committee

| Role | Question | Type |
|---|---|---|
| Growth analyst | Is the business growing profitably? | Agent with one tool |
| Strength analyst | Can it fund itself and survive a bad year? | Agent with one tool |
| Chair | What do we recommend, and where did they disagree? | Single model call, no tools |

Each analyst returns **ADVANCE**, **WATCH** or **PASS**. Plain Python then decides:

- Both agree: use that verdict.
- They differ: **WATCH**, and the console highlights the disagreement.
- An analyst failed: **WATCH**, marked "incomplete".

The chair explains the verdict but cannot change it.

**Two firm rules:** code calculates every number, and every claim must cite evidence IDs that exist.

## 4. Data

One free source: `https://data.sec.gov/api/xbrl/companyfacts/CIK{10-digit CIK}.json`. Hard-code the CIKs of your demo companies. Amazon is `0001018724`.

Send a `User-Agent` header with your contact details, which the SEC asks for. Keep it in `app/.env`. Save each response to disk, so you download it once.

### Metrics, all annual

| ID | Metric | Calculation |
|---|---|---|
| `revenue` | Revenue | From filing |
| `revenue_growth` | Revenue growth | This year ÷ last year − 1 |
| `operating_margin` | Operating margin | Operating income ÷ revenue |
| `net_income` | Net income | From filing |
| `operating_cash_flow` | Operating cash flow | From filing |
| `free_cash_flow` | Free cash flow | Operating cash flow − capital spending |
| `cash` | Cash | From filing |
| `long_term_debt` | Long-term debt | From filing |
| `current_ratio` | Current ratio | Current assets ÷ current liabilities |

Store this year and last year for each one, for example `revenue_2025`.

### Check your code against these Amazon figures

Read from the SEC on 2026-12-30:

| Figure | 2024 | 2025 |
|---|---|---|
| Revenue | $637.959B | $716.924B |
| Operating income | $68.593B | $79.975B |
| Operating cash flow | $115.877B | $139.514B |
| Capital spending | $82.999B | $131.819B |
| **Free cash flow** | **$32.878B** | **$7.695B** |

This makes a good first demo: revenue grew 12.4% while free cash flow fell by about 77%, so the two analysts have something real to disagree about.

### Two traps

- **Old tags stay in the data.** Amazon's `PaymentsToAcquirePropertyPlantAndEquipment` stops at 2016, and its current figures are under `PaymentsToAcquireProductiveAssets`. Taking the first tag that exists gives a figure nine years out of date. Try every candidate tag and use the one with the **latest `end` date**.
- **The `fy` field is the filing's year, not the figure's.** Use the `start` and `end` dates. Keep only 10-K rows covering about a year, and if a period repeats, use the latest `filed`.

## 5. The run file

This is the most important design choice. Every run is a list of events saved as JSON. The console draws itself from those events, whether they come from a file or a live server, so replay and live share the same interface code.

```ts
type Verdict = "ADVANCE" | "WATCH" | "PASS";
type AgentId = "growth" | "strength" | "chair";

interface Evidence {
  id: string;              // "free_cash_flow_2025"
  label: string;
  value: number;
  unit: "USD" | "%" | "x";
  period: string;          // "FY2025"
  formula: string | null;  // null when read directly from a filing
  inputs: string[];        // evidence IDs used in the formula
  sourceUrl: string | null;
}

interface Claim { text: string; evidenceIds: string[] }

interface Report {
  verdict: Verdict;
  summary: string;
  claims: Claim[];
  missing: string[];
}

interface Memo { headline: string; rationale: Claim[]; disagreement: string | null }

type RunEvent = { t: number } & (   // t = milliseconds since the run started
  | { type: "run_started"; ticker: string; company: string; version: string }
  | { type: "evidence_ready"; evidence: Evidence[] }
  | { type: "agent_started"; agent: AgentId }
  | { type: "tool_called"; agent: AgentId; tool: string; args: unknown }
  | { type: "tool_returned"; agent: AgentId; result: string }
  | { type: "agent_finished"; agent: AgentId; report: Report | null }
  | { type: "agent_failed"; agent: AgentId; error: string }
  | { type: "verdict"; verdict: Verdict; agreed: boolean; incomplete: boolean }
  | { type: "memo"; memo: Memo }
  | { type: "run_finished"; tokens: number }
);
```

Capital spending, current assets and similar inputs are stored as evidence too, so a formula can always be followed back to a filing.

## 6. The console

One screen with three areas:

```text
┌────────────────────────────────────────────────────────────┐
│ Amazon · FY2025      ▶ Replay  1x 4x      Verdict: WATCH    │
├───────────────────────────┬────────────────────────────────┤
│ GROWTH            ✓ done  │ EVIDENCE                       │
│  ▸ get_metrics(...)       │ Free cash flow FY2025          │
│  Revenue grew 12.4% [1]   │ $7.7B                          │
│                           │ = operating cash flow $139.5B  │
│ STRENGTH       ● running  │ − capital spending    $131.8B  │
│  ▸ get_metrics(...)       │ Source: SEC filing ↗           │
├───────────────────────────┴────────────────────────────────┤
│ Memo and disagreement               [ Approve ]  [ Reject ]│
└────────────────────────────────────────────────────────────┘
```

| ID | Requirement | Ship |
|---|---|---|
| C1 | Replay a saved run at 1x or 4x, or skip to the end | 1 |
| C2 | Show each agent as waiting, running, done or failed | 1 |
| C3 | Show each tool call with its input and output | 1 |
| C4 | Clicking a claim shows its evidence, formula, inputs and source link | 1 |
| C5 | Approve or reject with a note. Rejecting requires a reason. | 1 |
| C6 | Mark a claim "unsupported" if its evidence ID does not exist | 1 |
| C7 | Work with a keyboard and on a phone | 1 |
| C8 | Show two agents side by side and highlight disagreement | 2 |
| C9 | Switch between three companies | 2 |
| C10 | Include one saved run where an agent fails | 2 |
| C11 | Run live from your own machine | 2 |
| C12 | Compare agent versions and flag regressions | 3 |

On the public site, store approvals in the browser and label them "saved in this browser only". Show "Research demo, not financial advice" and the date of the run.

**Frontend structure:** one pure function, `applyEvent(state, event)`, builds all screen state. Test it well. Everything else is display components.

## 7. Build steps

Each step lists what is new to you. Finish the "Done when" line before moving on.

### Step 0: Real numbers

**New to you:** nothing. Plain Python.

- [ ] Delete `app/tools/researchAgentTools.py`, which returns Amazon's figures for every company
- [ ] Remove the old sub-agents, middleware and `llm.py` once you have copied anything useful
- [ ] Untrack the three `.pyc` files: `git rm --cached` each one
- [ ] Install `httpx` and `pytest`, and add them to the Pipfile
- [ ] Write `app/sec.py` to download, pick tags and calculate metrics

**Done when:** a test confirms the Amazon table in section 4.

### Step 1: One analyst

**New to you:** nothing. This is `create_agent`, `@tool` and `ToolStrategy` from your notes, pages 12 and 15–27.

- [ ] Write the growth analyst with one tool, `get_metrics(names)`, which returns stored evidence with IDs
- [ ] Return a typed `Report` using `response_format=ToolStrategy(Report)`
- [ ] Run it with `agent.stream(..., stream_mode="updates")`, and turn each step into a run event
- [ ] Remove claims with unknown evidence IDs and log them
- [ ] Save `web/public/runs/amzn.json`

```python
def build_get_metrics(evidence: dict[str, dict]):
    @tool
    def get_metrics(names: list[str]) -> str:
        """Read financial metrics by ID. Call this before making any claim."""
        return json.dumps({n: evidence.get(n, "not available") for n in names})
    return get_metrics
```

List the available IDs in the system prompt so the model does not guess them.

**Check this first:** Groq does not allow its native structured output together with tools. `ToolStrategy` avoids that by treating the report as another tool call. If the Groq model is unreliable with it, let the agent answer in text, then make a second call using `with_structured_output(Report, method="json_schema", strict=True)`.

**Done when:** one command creates a valid run file with cited claims.

### Step 2: Console, then deploy → **SHIP 1**

**New to you:** nothing in AI. This is your React work.

- [ ] Create `web/` with Vite, React and TypeScript
- [ ] Write the event types, `applyEvent` and its tests
- [ ] Build C1 to C7
- [ ] Deploy as a static site on Vercel, Netlify or Cloudflare Pages
- [ ] Write a short README with a GIF

**Done when:** someone else opens the link on a phone and can find where a number came from without help. **Add the link to your application now.**

### Step 3: Parallel agents

**New to you:** LangGraph. Read pages 37–39 of your notes, and skip Memory and RAG for now. You need four ideas:

| Idea | Meaning |
|---|---|
| State | A shared dictionary that every step can read |
| Node | A function that returns only the keys it changed |
| Edge | What runs next. Two edges leaving one node run in parallel. |
| Reducer | How parallel results combine. `operator.add` joins the lists. |

This skeleton was run on your installed versions. Both analysts start together and finish after one second, not two. Get it running first, then replace the `sleep` with your step 1 agent.

```python
import operator
import time
from typing import Annotated, TypedDict

from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph


class CommitteeState(TypedDict, total=False):
    ticker: str
    evidence: dict
    reports: Annotated[list, operator.add]  # both analysts append here
    verdict: str
    memo: str


def collect(state):
    return {"evidence": {"E1": "revenue"}}


def analyst(role):
    def node(state):
        emit = get_stream_writer()
        emit({"type": "agent_started", "agent": role})
        time.sleep(1)  # replace with your create_agent call
        emit({"type": "agent_finished", "agent": role})
        return {"reports": [{"agent": role, "verdict": "ADVANCE"}]}
    return node


def decide(state):
    votes = {r["verdict"] for r in state["reports"]}
    return {"verdict": votes.pop() if len(votes) == 1 else "WATCH"}


def chair(state):
    return {"memo": f"{state['ticker']}: {state['verdict']}"}


g = StateGraph(CommitteeState)
g.add_node("collect", collect)
g.add_node("growth", analyst("growth"))
g.add_node("strength", analyst("strength"))
g.add_node("decide", decide)
g.add_node("chair", chair)
g.add_edge(START, "collect")
g.add_edge("collect", "growth")
g.add_edge("collect", "strength")             # two edges out = parallel
g.add_edge(["growth", "strength"], "decide")  # a list = wait for both
g.add_edge("decide", "chair")
g.add_edge("chair", END)
graph = g.compile()

for event in graph.stream({"ticker": "AMZN"}, stream_mode="custom"):
    print(event)
```

- [ ] Run the skeleton. Then remove the reducer and read the error, so you know what it is for.
- [ ] Add your growth analyst, then the strength analyst
- [ ] Catch errors inside each analyst node, emit `agent_failed`, and return a failed report. Treat a failed report as incomplete in `decide`.
- [ ] Write the chair with `with_structured_output`
- [ ] Save runs for three companies, plus one with a forced failure
- [ ] Build C8 to C10 and redeploy

**Done when:** the live site shows overlapping agents, a disagreement and a failure.

### Step 4: Live runs → **SHIP 2 (v1)**

**New to you:** Server-Sent Events. Read pages 35–37.

- [ ] Add a FastAPI endpoint that sends `graph.stream(..., stream_mode="custom")` as events
- [ ] Use a normal `def` route and generator, so you do not need async yet
- [ ] Feed those events into the same `applyEvent`
- [ ] Keep it on your machine, and record a short video for the README

**Done when:** a live run and its replay look the same. You do not need a checkpointer, because approval happens after the run has finished.

### Step 5: Evals → **SHIP 3**

**New to you:** evaluation. Read pages 39–41. Start with a plain Python script, and add LangSmith later if you want it.

An eval is a test for output that varies: fixed inputs, automatic checks, and a score for each version.

| Check | How | Target |
|---|---|---|
| Citations exist | Code | 100% |
| Numbers match the cited evidence | Code, allowing for rounding | 100% |
| Finds the key point | Your list per company, such as "Amazon's free cash flow fell" | 4 of 5 |
| Acceptable verdict | Your allowed verdicts per company | 4 of 5 |
| Tokens per run | From usage data | No increase above 20% |

- [ ] Save evidence for five companies and write the expected points **before** running the agents
- [ ] Give each prompt and model combination a version, such as `v1`
- [ ] Save results to `web/public/evals/{version}.json`
- [ ] Change a prompt to fix a real failure, then compare `v1` with `v2`
- [ ] Build C12: scores by version, with regressions in red and a link to the failing run

**Done when:** you can say, with evidence, "v1 failed at X, I traced it to Y, and v2 fixed it." That is your best interview story and resume line.

## 8. Project layout

```text
app/
  sec.py            data and metrics            step 0
  schemas.py        Report, Claim, Memo         step 1
  analysts.py       agents, prompts and tool    step 1
  cli.py            run and save a run file     step 1
  graph.py          parallel committee          step 3
  api.py            live events                 step 4
evals/
  cases.json, run.py                            step 5
tests/
web/
  public/runs/      saved runs                  step 1
  src/events.ts     types and applyEvent        step 2
  src/components/                               step 2
```

Run Python from the repository root with `python -m app.cli AMZN`, and import with the full path, such as `from app.sec import ...`.

## 9. Limits and risks

| Risk | Response |
|---|---|
| Groq limits. Its docs list as little as 8,000 tokens a minute and 100 requests a day per model, though its pages disagree. | Check [your limits](https://console.groq.com/settings/limits). Build the interface from saved runs, and return only the requested metrics. |
| The model writes a wrong number | Check numbers against the cited evidence in step 5. Until then, read every saved run before publishing it. |
| A replay is mistaken for a live run | Label it "Recorded run" with its date |
| It becomes another stock-picking app | Lead with the console and evidence trail in the README and demo |
| Keys leak | The public site has no keys. Never put one in `web/`. |

**Models:** `openai/gpt-oss-20b` for analysts and `openai/gpt-oss-120b` for the chair, both on Groq.

## 10. Later

- **MCP server** with `get_metrics` and `get_run`, which is a listed bonus for the role. Do this first.
- Pausing a run for approval with LangGraph's `interrupt()` and a checkpointer
- Bull and bear debate
- Smooth display of traces with thousands of events
- Public live runs with a rate limit

## 11. References

- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- [Groq structured outputs](https://console.groq.com/docs/structured-outputs) and [rate limits](https://console.groq.com/docs/rate-limits)
- [LangGraph: thinking in graphs](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api)
- Page numbers refer to "LangChain notes: fundamentals to production"
