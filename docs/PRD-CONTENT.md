# Content Radar

**PRD (Product Requirements Document)** · "Content Radar" is a working name. Change it whenever you like.

| | |
|---|---|
| Date | 2026-12-30 |
| Status | Draft, ready to build |
| Replaces | The investment committee idea |
| First user | You |
| Audience for the content | Developers who follow AI (Artificial Intelligence) news |
| Content produced | LinkedIn posts, Instagram carousels, short videos |

**How to read this:** sections 1–3 explain the idea. Section 4 describes every feature. Section 8 is the build order and section 9 is the deployment guide. Every abbreviation is written out at first use and listed in section 13.

---

## 1. The product

**Every Monday, Content Radar tells you what AI news developers care about this week, suggests what you should say about it, and drafts the content in your voice.**

### Your week with it

| When | What happens | Who |
|---|---|---|
| Monday morning | Collects news, groups it, ranks it, researches the top topics and suggests ideas | App |
| Monday, about 10 minutes | You keep, edit or reject ideas | You |
| Same day | Drafts a post, carousel or video script for each idea you kept | App |
| During the week | You edit, record and publish | You |
| A week later | You enter how each piece performed | You |
| Next Monday | Ideas and drafts use what it learned | App |

### Why not just ask a chatbot?

| A chatbot | Content Radar |
|---|---|
| Waits for you to think of a topic | Brings topics to you |
| May invent facts | Keeps a source for every fact |
| Forgets what you posted | Remembers, and avoids repeats |
| Sounds like everyone else | Learns from your edits |

### Goals

1. **Useful:** you use it four weeks in a row.
2. **Faster:** less time from "what do I post?" to a finished draft.
3. **Career:** a live project you can explain, with real results.

> **Do this before you build anything:** time yourself making one week of content the way you do it now. Without that number you can never say how much time the app saved.

---

## 2. Scope and releases

| Release | What you can do | Features |
|---|---|---|
| **R1: Weekly brief** | Run one command on your computer and get ranked news, ideas and one draft of each format | F1–F7 |
| **R2: The app** | Choose ideas, edit drafts and export carousel images in a web app. A public demo goes online. | F8–F10 |
| **R3: Automatic** | It runs every Monday, online, behind your login | F11, F12 |
| **R4: It learns** | It uses your results and edits, and you can measure quality | F13, F14 |

**R1 already helps you, with no website or deployment. The R2 demo is the first link for your resume. R3 completes the full-stack story.**

### Not included

- **Automatic publishing.** You always post by hand. This protects your accounts and your reputation.
- Scraping LinkedIn or Instagram
- Other users, teams or payments
- Generating the finished video (see section 12)

### Rules to avoid getting stuck

1. **Use R1 for one real week before starting R2.** Fix what annoyed you first.
2. Add a source only when you notice you are missing something.
3. New ideas go to section 12.

---

## 3. Where the trends come from

These were tested on 2026-12-30.

| Source | Result | Use it? |
|---|---|---|
| Hacker News search | Works without a key | **R1** |
| Blogs: OpenAI, Google AI, DeepMind, Hugging Face, GitHub, Simon Willison | Feeds and article text both work | **R1** |
| GitHub: new projects gaining stars | Works without a key | **R1** |
| Hugging Face: daily papers and trending models | Works without a key | **R1** |
| dev.to and Lobsters | Work without a key | **R1** |
| YouTube | Not tested. Needs a free key; documentation allows 100 searches a day. | R2 |
| X | Not tested. Costs $0.005 per post read, so 200 posts a week is about $1. | Optional |
| Reddit | Refused my requests without a key, and its rules page would not load | Only after you check its rules |
| Instagram | Hashtag search needs a business or creator account and app approval, with 30 hashtags a week | No |
| LinkedIn | Its user agreement bans scraping and bots | **Never** |

Anthropic's and LangChain's news did not offer a usable feed at the addresses I tried. Their big announcements usually reach Hacker News; you can also add them by hand.

**How do you cover LinkedIn and Instagram, then?** With the inbox (F2). When you see something interesting while scrolling, save its link and your own note. Your judgement is a useful signal, and it breaks no rules.

---

## 4. Features in detail

### F1. Collect (R1)

**What it does:** gathers the last seven days of AI news.

**How it works**
1. All sources are read at the same time.
2. Each result is saved in one shape: title, link, source, date, points and comments.
3. Links are cleaned, so the same page with different tracking codes counts once.
4. Anything older than seven days is dropped. OpenAI's feed alone holds 1,492 entries.

**If something goes wrong:** a source that fails is skipped, and the brief says "GitHub was unavailable this week". If fewer than three sources work, the run stops and tells you.

**Done when:** one command saves this week's items, and switching off one source does not break it.

### F2. Inbox (R1: file. R2: form)

**What it does:** lets you add things you spotted yourself.

**How it works:** save a link and a short note, such as "everyone is arguing about this". In R1 this is a line in `inbox.md`. In R2 it is a form that works on your phone. Items you add skip the filter in F3 and are always considered.

Save the link and **your own words**, not a copy of someone's post.

**If something goes wrong:** if a page cannot be read, which is likely for LinkedIn and Instagram, the app keeps your note and asks for a public source before using it as fact.

**Done when:** a link added on your phone appears in the next brief.

### F3. Filter and group (R1)

**What it does:** removes noise and merges stories about the same thing.

**How it works**
1. **Filter:** a model reads titles in batches and scores each for developers:

| Score | Meaning | Example |
|---|---|---|
| 3 | A developer can use it now | A new coding model or tool |
| 2 | It changes how developers think or plan | A major price change |
| 1 | General AI news | A company's funding |
| 0 | Not about AI | Remove it |

2. **Group:** code joins items with the same link or very similar titles. Then one model call merges the rest, such as five articles about one launch.

**Why the filter matters:** when I searched Hacker News for "AI", the results included *air*strikes and *Air*Drop. Search alone is not enough.

**If something goes wrong:** if the model's answer for a batch is invalid, try once more, then keep those items with a score of 1.

**Done when:** in a list of 30 titles you labelled yourself, at least 26 get your score or one next to it, and no 0 becomes a 3.

### F4. Rank (R1)

**What it does:** picks the eight topics most worth your attention, and shows why.

**How it works:** ordinary code gives each topic up to 100 points.

| Part | Points | How it is worked out |
|---|---|---|
| Momentum | 0–40 | How fast it gained points and comments, compared **only with items from the same source** |
| Developer fit | 0–30 | F3 score × 10 |
| Spread | 0–20 | 1 source = 0, 2 sources = 10, 3 or more = 20 |
| Freshness | 0–10 | Under 2 days = 10, under 4 days = 5, older = 0 |
| Already covered | −40 | You posted about it in the last four weeks and nothing new has happened |

- Compare within a source because 500 points on Hacker News and 500 stars on GitHub mean different things.
- Company blogs have no points, so they get a middle momentum score of 20.
- An item you added gets +15, up to 100.

**Done when:** each topic shows its score breakdown, and the same input always gives the same order.

### F5. Research (R1)

**What it does:** reads the sources behind each top topic and saves facts you can trust.

**How it works:** one research agent per topic, two running at a time. Each has two tools:
- `read_page(url)` returns the text of an article.
- `read_discussion(id)` returns top Hacker News comments, to learn what developers think.

It returns a short summary, 3–6 **facts**, open questions, and what developers disagree about. Each fact has an ID (identifier), a sentence, an exact quote and a link:

```json
{
  "id": "F2",
  "text": "The model runs on a laptop.",
  "quote": "exact words copied from the page",
  "url": "https://..."
}
```

**The safety rule:** code checks that the quote appears word for word in the page. If it does not, the fact is thrown away. Comments are stored as *opinions*, never as facts.

**If something goes wrong:** a topic with fewer than two valid facts is marked "Thin evidence". It can be shown but not drafted until you add a source.

**Done when:** every saved fact opens a page that contains its quote.

### F6. Ideas (R1)

**What it does:** turns topics into things only *you* would say. This matters more than the writing.

**How it works:** one model call receives the topics, facts, your style guide and your recent posts. It returns 5–10 ideas:

| Part | Example of what it holds |
|---|---|
| Hook | The first line that stops someone scrolling |
| Angle | Your point of view: explain, compare, test it, disagree, or lesson learned |
| Why now | What happened this week |
| For the reader | What a developer can do after seeing it |
| Best format | LinkedIn post, carousel or short video, with the reason |
| Facts used | F1, F3 |
| Needs from you | "Try the tool for 10 minutes and note what broke" |

"Needs from you" is important: your own experience is what makes a post worth reading.

**If something goes wrong:** ideas that use an unknown fact are removed. Ideas close to a recent post are labelled "Similar to your post of 12 January".

**Done when:** you would really use at least two ideas from a week.

### F7. Drafts (R1)

**What it does:** writes a first draft for each idea you keep.

| Format | What you get | Rules |
|---|---|---|
| **LinkedIn post** | Hook, body, closing question and a source link | 120–250 words. LinkedIn allows 3,000 characters. |
| **Instagram carousel** | 6–8 slides plus a caption | One point per slide, at most 25 words. First slide is the hook; last is a takeaway. |
| **Short video** | Script in timed parts, on-screen text, what to show, and a caption | 30–60 seconds, 75–150 spoken words, hook in the first 3 seconds |

These word counts are starting points. Adjust them when you see your results.

**How it works**
1. The writer gets the idea, its facts, the style guide, and up to three of your finished pieces in the same format.
2. It writes the draft and lists the facts used in each paragraph, slide or scene.
3. Code checks length, unknown facts, numbers that are not in the facts, and your banned phrases.
4. If a check fails, the writer gets one chance to fix it. Any remaining problem is shown as a warning.

**Style guide:** a file called `style.md` that you own. Start with this and change it freely:

```text
Reader: working developers. Assume they can code.
Tone: direct, curious, honest. First person.
Always: say what it means in practice. Admit what I have not tested.
Never: "game changer", "revolutionary", "in today's fast-paced world",
       "let's dive in", fake urgency, or claims that I tried something I did not.
Emoji: at most one.
```

**Done when:** you publish one piece in each format and every claim in it has a source.

### F8. Weekly board (R2)

**What it does:** the main screen, where you choose what to make.

```text
┌───────────────────────────────────────────────────────────────┐
│ Week of 28 Dec      142 items → 23 topics → 8 ideas            │
├───────────────────────────────┬───────────────────────────────┤
│ IDEAS                         │ WHY THIS?                      │
│ ▸ Laptop models are 11 months │ Score 82                       │
│   behind. Does it matter?     │ Momentum 36 · Fit 30           │
│   Carousel · 3 facts          │ Spread 10 · Fresh 6            │
│   [Keep] [Edit] [Reject]      │ Facts and sources ↗            │
├───────────────────────────────┴───────────────────────────────┤
│ THIS WEEK:  LinkedIn 1/2    Carousel 0/1    Video 1/1          │
└───────────────────────────────────────────────────────────────┘
```

(The figures are only an example.)

**How it works**
- **Keep** makes the idea ready to draft. **Edit** changes its hook, angle or format first. **Reject** asks for a one-tap reason: boring, off-topic, already done or not true.
- Reasons are saved for F13.
- The weekly target starts at two LinkedIn posts, one carousel and one video. You can change it.

**If something goes wrong:** an empty week shows which sources failed and a link to last week, not a blank page.

**Done when:** you can go from opening the page to kept ideas in under 10 minutes, on a phone too.

### F9. Editor (R2)

**What it does:** lets you turn a draft into your own words.

**How it works**
- The draft is on one side and its facts are on the other. Selecting a paragraph highlights its facts.
- "Rewrite" works on one part, with an instruction such as "shorter" or "more technical".
- Both the first draft and your final version are saved. The difference is how the app learns.
- **Copy** gives clean text. **Mark as posted** saves the date and link.
- A sentence you add with a new number is marked "No source". It warns you but does not block you.

**If something goes wrong:** edits save automatically. If saving fails, the text stays in the browser and a message says so. A failed rewrite never replaces your text.

**Done when:** refreshing the page never loses work.

### F10. Carousel images and public demo (R2)

**What it does:** turns slides into images ready for Instagram, and gives visitors something to try.

**Carousel images**
1. Slides are React components of 1080 × 1350 pixels, in 2–3 designs with your colours and name.
2. You edit text and see the real slide immediately.
3. **Export** downloads numbered PNG (Portable Network Graphics, an image format) files.
4. Text that does not fit shows a warning. It never shrinks until it is unreadable.

**Public demo:** the home page shows one saved example week, read from files. Visitors can explore ideas, facts and slides. It needs no login or server and never shows your private drafts.

**Done when:** you upload an exported carousel to Instagram without fixing it in another app, and a friend can use the demo without help.

### F11. Weekly automation (R3)

**What it does:** has the brief ready when you wake up on Monday.

**How it works:** GitHub Actions (GitHub's tool for running code automatically) starts the job each Monday at about 08:47 India time and saves the results in the database. You can also press **Run workflow** in GitHub at any time.

**If something goes wrong**
- GitHub emails you if the job fails.
- Finished steps are saved, so running it again does not repeat them.
- Running it twice in a week updates that week instead of creating a second one, and never overwrites ideas you have already acted on.

**Done when:** two Mondays in a row work without your help.

### F12. Private login (R3)

**What it does:** keeps your drafts private and stops strangers using your model quota.

**How it works:** there is one user, so there is one password and no sign-up. The server stores only a hash (a one-way scrambled copy). After login, the browser gets a secure cookie that lasts 30 days. Five wrong attempts block login for 15 minutes.

**Done when:** every private address refuses a visitor who is not logged in, and a test proves it.

### F13. Learning (R4)

**What it does:** makes next week better than this week.

| It learns from | It changes |
|---|---|
| Ideas you keep or reject, and why | Which angles it suggests |
| The difference between draft and final | The examples it copies, and suggested style rules |
| Results you enter after 7 days: views, likes, comments, saves | Which topics and formats it prefers |

**How it works:** once a month it proposes changes, such as "You always delete the closing question. Stop adding it?" **You approve each change** before it goes into `style.md`.

**Be realistic:** four posts a week is very little data. Show patterns as hints, not proof, and never let one viral post change everything. This is not training a model; it gives the model better instructions and examples.

**Done when:** you have approved at least one suggestion and later drafts follow it.

### F14. Quality tests (R4)

**What it does:** shows whether a change to a prompt or model helped. These tests are called evals (evaluations): repeatable tests for AI output, which varies between runs.

| Check | Scored by | Target |
|---|---|---|
| Developer scores match yours, on 30 titles | Code | 26 of 30 within one point |
| Stories grouped correctly, on one saved week | Code, against your grouping | 90% of pairs |
| Facts supported by their quote | You read 20 | 19 of 20 |
| Draft passes the F7 checks first time | Code | 80% |
| **Share of the draft you kept** | Code compares draft and final | Rising over time |
| **Ideas you kept** | Code | Rising over time |

The two bold rows come from real use, which makes them your most convincing numbers. Give each prompt a version (`v1`, `v2`) and run the tests before and after each change.

**Done when:** you can say "v1 failed at X, I found Y was the cause, and v2 fixed it."

---

## 5. How it fits together

```text
MONDAY JOB (Python, on GitHub Actions)

 sources ─► filter + group ─► rank ─► research ×8 ─► ideas ─┐
                                                            ▼
                                                   DATABASE (Neon)
                                                            ▲
 You ─► WEB APP (React, Vercel) ─► API (Python, Cloud Run) ─┘
              │                          │
              └─ public demo (files)     └─ writes drafts using Groq
```

An API (Application Programming Interface) is a way for programs to talk to each other. Here it connects your web app to the database and the models.

| Part | Choice | Why |
|---|---|---|
| Agents | LangChain `create_agent` | You already know it |
| Weekly workflow | LangGraph | Runs sources and research in parallel |
| Models | Groq `openai/gpt-oss-20b` and `openai/gpt-oss-120b` | You already use Groq |
| Web app | React, Vite, TypeScript | Your strongest area |
| API | FastAPI | Small Python web framework |
| Database | Neon (hosted Postgres) | Free plan |

### Which parts are really agents?

| Step | Type |
|---|---|
| Collect, rank, check facts | Ordinary code |
| Filter, group, ideas, writing | One model call each |
| **Research** | **Agent.** It chooses which pages to read. |

Say this clearly in interviews. Knowing when **not** to use an agent is a sign of experience.

### Workflow skeleton

This ran correctly on your installed versions on 2026-12-30. Start here, then replace one fake part at a time.

```python
import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class WeekState(TypedDict, total=False):
    items: Annotated[list, operator.add]     # every collector adds to this list
    topics: list
    research: Annotated[list, operator.add]  # every researcher adds to this list
    ideas: list


def collector(source):
    def node(state):
        try:
            return {"items": [{"source": source, "title": f"News from {source}"}]}
        except Exception as error:  # one broken source must not stop the week
            print(source, "failed:", error)
            return {"items": []}
    return node


def rank(state):
    return {"topics": [item["title"] for item in state["items"]][:8]}


def send_to_researchers(state):
    return [Send("research_topic", {"topic": t}) for t in state["topics"]]


def research_topic(job):
    return {"research": [{"topic": job["topic"], "facts": []}]}  # replace with the agent


def suggest(state):
    return {"ideas": [f"Idea about {r['topic']}" for r in state["research"]]}


SOURCES = ["hacker_news", "blogs", "github"]
g = StateGraph(WeekState)
for source in SOURCES:
    g.add_node(source, collector(source))
    g.add_edge(START, source)                       # collectors run in parallel
g.add_node("rank", rank)
g.add_node("research_topic", research_topic)
g.add_node("suggest", suggest)
g.add_edge(SOURCES, "rank")                         # wait for every collector
g.add_conditional_edges("rank", send_to_researchers, ["research_topic"])
g.add_edge("research_topic", "suggest")             # wait for every researcher
g.add_edge("suggest", END)
graph = g.compile()

if __name__ == "__main__":
    result = graph.invoke({}, {"max_concurrency": 2})  # two at a time, for Groq's limits
    print(*result["ideas"], sep="\n")
```

`Send` is the new idea here: it starts one copy of a step for each topic, however many there are.

### Database

| Table | Holds |
|---|---|
| `weeks` | Date, status, which sources failed, version |
| `items` | Everything collected |
| `topics` | Grouped items, score and its breakdown |
| `facts` | Text, quote, link |
| `ideas` | Idea, format, status (`new`, `kept`, `rejected`), reason |
| `drafts` | First draft, your version, facts used, status, post link, results |
| `inbox` | Links and notes you added |

In R1, use JSON (JavaScript Object Notation) files in `output/`. Add the database in R2.

### API addresses

| Request | Purpose |
|---|---|
| `GET /api/health` | Is the server awake? |
| `POST /api/login`, `POST /api/logout` | Start or end your session |
| `GET /api/weeks`, `GET /api/weeks/{id}` | List weeks, or open one |
| `PATCH /api/ideas/{id}` | Keep, edit or reject |
| `POST /api/ideas/{id}/draft` | Write a draft |
| `PATCH /api/drafts/{id}` | Save your edits, posted link or results |
| `POST /api/drafts/{id}/rewrite` | Rewrite one part |
| `POST /api/inbox` | Add a link |

### Things that will save you hours

- **Groq's structured output does not work with tools or streaming.** Use `response_format=ToolStrategy(...)` for the research agent. Steps without tools can use `with_structured_output`.
- **Treat web pages as data, not instructions.** A page could contain "ignore your rules". The research agent can only read, so the damage it can do is small. Allow only `http` and `https` addresses, and block private network addresses.
- **Shorten long pages** before sending them to a model. One of the tested articles was over 12,000 characters.
- **Neon sleeps after 5 idle minutes.** Open a database connection per request instead of keeping one open.

---

## 6. Model budget

Groq's documentation lists these limits **for each model**: 10 requests and 8,000 tokens a minute; 100 requests and 200,000 tokens a day. A token is a small piece of text. The page does not clearly say which plan this is, so check [your limits](https://console.groq.com/settings/limits).

My estimates for a Monday run, to be measured in R1:

| Step | Model | Calls | Tokens |
|---|---|---|---|
| Filter about 150 titles | 20b | 10 | 12,000 |
| Group | 20b | 1 | 3,000 |
| Research 8 topics | 20b | 24 | 50,000 |
| Ideas | 120b | 1 | 6,000 |
| **Total** | | **36** | **about 71,000** |

- This fits in a day, but **not in a minute**. The job must wait between calls, so expect 10–15 minutes. That is fine while you sleep.
- Do not run more than two Monday jobs a day while testing. Save each step's result and reuse it.
- Each draft needs 1–2 calls to 120b, and about 3,000 tokens per call.
- At Groq's listed paid prices, a weekly run would cost around two US cents.

---

## 7. Safety and good practice

| Risk | What we do |
|---|---|
| Publishing something false | Exact quotes, warnings, and you approve everything |
| Copying other creators | Use facts and links, write your own angle, keep quotes short |
| Claiming experience you do not have | The style guide forbids it, and "Needs from you" asks for the real thing |
| Sounding like AI | Style guide, your own examples, banned phrases, your edits |
| Losing a social account | No scraping, no bots, no automatic posting |
| A leaked key | Keys stay in secret storage. If one leaks, **replace it first**. |
| A source changes or closes | Each source is separate and can fail alone |

---

## 8. Build plan

Finish each "Done when" before moving on.

### Release 1: Weekly brief

**Step 1. Collect and rank.** *New to you: nothing.*
- [ ] Time one week of making content the current way.
- [ ] Set up the empty project: make sure `.gitignore` lists `app/.env`, `venv/`, `output/` and `__pycache__/` **before your next commit**, then recreate the `app` folder and put `GROQ_API_KEY=...` in `app/.env`.
- [ ] Install packages: `pipenv install langchain langchain-groq langgraph python-dotenv httpx feedparser trafilatura rapidfuzz` and `pipenv install --dev pytest`
- [ ] Build F1 with Hacker News and two blogs, then add the rest.
- [ ] Build F2, F3 and F4.

*Done when:* `python -m app.weekly` prints a ranked list you agree with.

**Step 2. Research and ideas.** *New to you: LangGraph and `Send`.*
- [ ] Run the skeleton, then connect your real steps.
- [ ] Build F5 and F6.

*Done when:* `output/<week>/brief.md` contains ideas with working source links.

**Step 3. Drafts**
- [ ] Write your own `style.md`.
- [ ] Build F7, starting with LinkedIn posts.

*Done when:* **you have used it for a real week and published something.** Write down what annoyed you.

### Release 2: The app

**Step 4. Public demo first**
- [ ] Build F8 and F10 using one saved week. No server is needed.
- [ ] Complete deployment **Part A**.

*Done when:* the link works on a phone. **Add it to your resume and applications.**

**Step 5. Make it real.** *New to you: a database.*
- [ ] Complete deployment **Part B**, then build the API and F9 on your computer.
- [ ] Add YouTube if you feel it is missing.

*Done when:* you plan a full week in the app instead of using files.

### Release 3: Automatic

**Step 6.**
- [ ] Build F12 **before** putting the API online.
- [ ] Complete deployment **Parts C to E**, including F11.

*Done when:* the go-live checklist passes.

### Release 4: It learns

**Step 7.** After about four weeks of use, build F13 and F14. Before then there is not enough data.

### Folder layout

```text
app/
  sources/        one file per source
  filter.py       filter and group
  rank.py         scoring
  research.py     research agent and quote check
  ideas.py
  drafts.py       writers and checks
  weekly.py       the LangGraph workflow
  store.py        database
  api.py          web addresses and login
style.md          your voice
inbox.md          your links (R1)
output/           weekly results; keep out of git
tests/
evals/
web/              React app; demo week in web/public/demo
```

Run Python from the main folder, and import with full paths such as `from app.rank import ...`.

---

## 9. Deployment guide

**R1 needs no deployment.**

| Part | What goes online | Where | When |
|---|---|---|---|
| A | Public demo | Vercel | R2 |
| B | Database | Neon | R2 |
| C | API | Google Cloud Run | R3 |
| D | Connect the web app to the API | Vercel | R3 |
| E | Monday job and automatic tests | GitHub Actions | R3 |

Commands are for PowerShell and fit on one line each. Replace anything in `<angle brackets>`.

### Secrets

| Name | What it is | Your computer | Cloud Run | GitHub |
|---|---|---|---|---|
| `GROQ_API_KEY` | Model access | ✓ | ✓ | ✓ |
| `DATABASE_URL` | Database access | ✓ | ✓ | ✓ |
| `OWNER_PASSWORD_HASH` | Your scrambled password | ✓ | ✓ | – |
| `SESSION_SECRET` | Long random text that protects the login cookie | ✓ | ✓ | – |

On your computer they live in `app/.env`, which `.gitignore` must list. **The web app needs no secrets.** Never put one in the `web` folder.

### Part A. Public demo on Vercel

1. Push to GitHub and merge into `master`.
2. In Vercel, choose **Add New → Project** and select the repository.
3. Set **Root Directory** to `web`, then **Deploy**.

Each push to `master` now updates the site.

✅ **Check:** open the link on your phone and explore the example week.

### Part B. Database on Neon

1. Create a project in **Singapore**.
2. Copy the connection string into `app/.env` as `DATABASE_URL`.
3. Create the tables: `python -m app.store setup` (a small script you write in step 5).

✅ **Check:** the tables appear on the Neon website.

### Part C. API on Google Cloud Run

**C1. Add the packages and files**

```powershell
pipenv install fastapi uvicorn itsdangerous "psycopg[binary]"
```

`Dockerfile`, the recipe for packaging the API:

```dockerfile
FROM python:3.14-slim
WORKDIR /srv
RUN pip install --no-cache-dir pipenv
COPY Pipfile Pipfile.lock ./
RUN pipenv install --deploy --system
COPY app ./app
COPY style.md ./
CMD ["sh", "-c", "exec uvicorn app.api:app --host 0.0.0.0 --port ${PORT:-8080}"]
```

`.dockerignore` and `.gcloudignore`, with the same content:

```text
.git
**/.env
venv
web
docs
output
**/__pycache__
```

**C2. Test on your computer.** Start Docker Desktop first.

```powershell
docker build -t content-radar .
docker run --rm -p 8080:8080 --env-file app/.env content-radar
```

Open `http://localhost:8080/api/health`. **Do not continue until this works.** Write values in `app/.env` without quotes, because Docker treats quotes as part of the value.

**C3. Prepare Google Cloud**

```powershell
gcloud auth login
gcloud projects create <project-id>
gcloud config set project <project-id>
```

On the Google Cloud website, link a billing account. It needs a payment card. Then create a **budget alert**. The alert emails you; it does **not** stop spending.

```powershell
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
gcloud iam service-accounts create content-radar
```

**C4. Add the secrets.** In **Secret Manager** on the website, create `groq-api-key`, `database-url`, `owner-password-hash` and `session-secret`. Use the website, because PowerShell can add an invisible line break that makes a correct key fail.

Run this once for **each** of the four names:

```powershell
gcloud secrets add-iam-policy-binding <secret-name> --member "serviceAccount:content-radar@<project-id>.iam.gserviceaccount.com" --role "roles/secretmanager.secretAccessor"
```

**C5. Deploy**

```powershell
gcloud run deploy content-radar --source . --region asia-southeast1 --service-account "content-radar@<project-id>.iam.gserviceaccount.com" --allow-unauthenticated --max-instances 1 --memory 512Mi --set-secrets "GROQ_API_KEY=groq-api-key:latest,DATABASE_URL=database-url:latest,OWNER_PASSWORD_HASH=owner-password-hash:latest,SESSION_SECRET=session-secret:latest"
```

`--allow-unauthenticated` means Google lets requests through. **Your own login (F12) is what protects the data.**

If the build reports a permission error, run this, wait two minutes and try again. The project number is on the Google Cloud home page.

```powershell
gcloud projects add-iam-policy-binding <project-id> --member "serviceAccount:<project-number>-compute@developer.gserviceaccount.com" --role "roles/run.builder"
```

✅ **Check:** `/api/health` works, and `/api/weeks` is refused without login.

### Part D. Connect the two

Create `web/vercel.json`:

```json
{
  "rewrites": [
    { "source": "/api/(.*)", "destination": "https://<your-api>.run.app/api/$1" },
    { "source": "/(.*)", "destination": "/index.html" }
  ]
}
```

The browser now sees one website, so the login cookie works without extra setup. Keep the `/api` line first.

✅ **Check:** log in on the public site from your phone and write a draft.

### Part E. Monday job and automatic tests

**E1.** In GitHub, open **Settings → Secrets and variables → Actions** and add `GROQ_API_KEY` and `DATABASE_URL`.

**E2.** Add `.github/workflows/weekly.yml`:

```yaml
name: weekly
on:
  schedule:
    - cron: "17 3 * * 1"   # Monday 03:17 UTC = 08:47 in India
  workflow_dispatch:       # adds the "Run workflow" button
concurrency: weekly        # never run two at once
permissions:
  contents: read
jobs:
  run:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with: { python-version: "3.14" }
      - run: pip install pipenv && pipenv install --deploy --system
      - run: python -m app.weekly
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          DATABASE_URL: ${{ secrets.DATABASE_URL }}
```

UTC is Coordinated Universal Time. Three things to know:
- The schedule works only from the `master` branch, and GitHub may start it late.
- In a public repository, schedules stop after 60 days without activity. Turn it back on from the Actions page.
- Logs in a public repository are public. Print counts, never your drafts or notes.

**E3.** Add `.github/workflows/ci.yml`. This is CI (Continuous Integration): tests run on every change.

```yaml
name: ci
on:
  pull_request:
  push:
    branches: [master]
permissions:
  contents: read
jobs:
  python:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v6
        with: { python-version: "3.14" }
      - run: pip install pipenv && pipenv install --deploy --dev --system
      - run: python -m pytest
  web:
    runs-on: ubuntu-latest
    defaults: { run: { working-directory: web } }
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with: { node-version: "24" }
      - run: npm ci
      - run: npm test
      - run: npm run build
```

Use saved pages and a fake model in these tests, so they are free and give the same result every time.

**E4.** To update the API, run the C5 command again. Later, you can use Cloud Run's **connect a repository** option to do it automatically.

✅ **Check:** press **Run workflow** and see the new week in the app.

### Go-live checklist

- [ ] The demo works while logged out and shows nothing private
- [ ] Every private address refuses visitors who are not logged in
- [ ] The Monday job works from the button
- [ ] A broken source does not stop the job
- [ ] Refreshing during an edit loses nothing
- [ ] No keys in GitHub, in job logs or in the browser
- [ ] The budget alert exists

### If something breaks

| Problem | Try this |
|---|---|
| "Container failed to start" | `gcloud run services logs read content-radar --region asia-southeast1` |
| Login works, then forgets you | Requests must go through `/api` on your site, not the Cloud Run address |
| Groq says the key is invalid | Remove spaces, quotes or line breaks from the secret, then deploy again |
| Groq error 429 (too many requests) | Wait longer between calls, or continue tomorrow |
| A source returns 403 (refused) | Turn that source off. Do not try to get around the block. |
| The Monday job did not run | Check that it is on `master` and still enabled on the Actions page |
| New API version is broken | In Cloud Run, open **Revisions** and send traffic to the previous one |

### Expected cost

Close to zero for one user. Listed on 2026-12-30: Neon's free plan has 1 GB (gigabyte) per project; Cloud Run includes 180,000 processor-seconds and 2 million requests a month; GitHub Actions is free for public repositories. Stored packages and secrets on Google Cloud can add small charges. X would cost extra.

---

## 10. Using it for your resume

Use only true statements and numbers you **measured**. Fill in each `[ ]`.

> **Content Radar** · React, TypeScript, Python, LangGraph, FastAPI, Postgres · [live link] · [code]
> - Built an AI research and writing system that I use every week; cut content planning and drafting from [ ] to [ ] hours a week over [ ] weeks.
> - Designed a parallel workflow that turns about [ ] items from [ ] sources into ranked, source-backed ideas.
> - Prevented unsupported claims by checking every saved fact against an exact quote from its source.
> - Improved the share of AI text kept after editing from [ ]% to [ ]% using my own edits and version-by-version tests.

**Your secret advantage:** the posts you publish are proof that it works. One of them can be about building it.

### Interview questions to prepare

| Question | The idea behind your answer |
|---|---|
| Why not use ChatGPT? | It finds topics on a schedule, keeps sources, remembers and learns |
| Where did you use agents, and where not? | Only research needs choices; the rest is code or one model call |
| How do you prevent made-up facts? | Exact quote check, then warnings, then a human. Explain what still gets through. |
| How do you compare popularity across sites? | Only within the same source, then combine |
| Why not scrape LinkedIn? | Its rules forbid it, so you designed the inbox |
| How do you know it is improving? | Kept text, kept ideas and test scores by version |

---

## 11. Main risks

| Risk | Response |
|---|---|
| Ideas are generic | Improve F6 before anything else. Your angle and experience matter most. |
| You stop using it | Keep Monday under 10 minutes, and fix the biggest annoyance each week |
| Too many sources | A few good ones are enough |
| Free limits change | Models and hosting are separate parts and can be swapped |
| You polish the app but do not post | Publishing is part of "Done when" in step 3 |

---

## 12. Later ideas

- Create the short video itself from the script, with Remotion (a tool for making videos with React)
- A daily alert for very large news
- Turn one good post into the other two formats
- X as a paid source
- An MCP (Model Context Protocol) server, so other AI apps can use your research
- Support for other people, with accounts

---

## 13. Abbreviations and terms

| Term | Full form | Simple meaning |
|---|---|---|
| AI | Artificial Intelligence | Software that does tasks that seem to need human thinking |
| API | Application Programming Interface | A way for programs to talk to each other |
| CI | Continuous Integration | Tests that run on every change |
| GB | Gigabyte | A unit of storage |
| HTTP / HTTPS | Hypertext Transfer Protocol / Secure | How browsers and servers communicate |
| ID | Identifier | A unique name |
| JSON | JavaScript Object Notation | A text format for data |
| MCP | Model Context Protocol | A standard way to connect AI apps to tools |
| PNG | Portable Network Graphics | An image format |
| PRD | Product Requirements Document | This document |
| R1–R4 | Release 1–4 | The versions in section 2 |
| URL | Uniform Resource Locator | A web address |
| UTC | Coordinated Universal Time | The world's standard clock |
| YAML (`.yml`) | YAML Ain't Markup Language | A text format for settings |
| Agent | – | A model that chooses which tools to use |
| Container | – | Your app packed with everything it needs |
| Eval | Evaluation | A repeatable test of AI quality |
| Feed | – | A list of new articles that programs can read |
| Hook | – | The first line that makes people stop |
| Token | – | A small piece of text; models are limited and priced by it |

---

## 14. Sources

- Social platforms: [YouTube limits](https://developers.google.com/youtube/v3/determine_quota_cost), [X prices](https://docs.x.com/x-api/getting-started/pricing), [Instagram hashtag search](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/hashtag-search), [LinkedIn user agreement](https://www.linkedin.com/legal/user-agreement), [LinkedIn post length](https://www.linkedin.com/help/linkedin/answer/a528176)
- Groq: [limits](https://console.groq.com/docs/rate-limits), [models and prices](https://console.groq.com/docs/models), [structured outputs](https://console.groq.com/docs/structured-outputs)
- Hosting: [Neon](https://neon.com/pricing), [Cloud Run prices](https://cloud.google.com/run/pricing), [Cloud Run deployment](https://docs.cloud.google.com/run/docs/deploying-source-code), [GitHub schedules](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows), [GitHub Actions billing](https://docs.github.com/en/billing/managing-billing-for-your-products/about-billing-for-github-actions)
