# Riverside Campus Hostel Helpdesk | Capstone Project

An end-to-end AI application built for hostel residents at Riverside Campus. The system answers questions from verified hostel documents with citations, uses custom deterministic calculation and drafting tools, routes every incoming request via a LangGraph state machine, remembers multi-turn conversational context, and politely declines out-of-scope or unsafe requests.

---

## 1. User and Job
- **Target User:** University students residing in Riverside Campus hostel blocks.
- **Clear Job:** Provide instant, authoritative assistance for residential regulations, curfew guidelines, dining mess schedules, leave/night-out pass procedures, and maintenance repair turnaround SLAs, while computing overdue late fees and drafting formal maintenance repair tickets.

---

## 2. Architecture

Every request passes through a LangGraph workflow with an LCEL rewrite chain, an LLM router, and three dedicated branches:

```mermaid
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	rewrite(rewrite)
	route(route)
	docs(docs)
	agent(agent)
	tools(tools<hr/><small><em>__tools = today, add_days, calculate_late_fee, draft_maintenance_complaint</em></small>)
	decline(decline)
	__end__([<p>__end__</p>]):::last
	__start__ --> rewrite;
	agent -.-> __end__;
	agent -.-> tools;
	rewrite --> route;
	route -.-> agent;
	route -.-> decline;
	route -.-> docs;
	tools --> agent;
	decline --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

### Workflow Execution Path:
1. **`rewrite` Node:** An LCEL prompt chain examines prior conversation turns (`history`) and turns follow-up questions into standalone queries.
2. **`route` Node:** Gemini selects one of three discrete routes (`docs`, `tools`, `decline`). Plain Python code parses the label with a safe fallback to `docs`.
3. **`docs` Route:** Retrieves the top 4 semantic chunks from the vector store and generates a grounded response citing source passages (`[1]`, `[2]`), or returns the exact fallback sentence if the answer is missing.
4. **`tools` Route:** An agent loop bound to custom Python tools executes calculations or drafts, constrained by a strict step limit (`STEP_LIMIT = 16`).
5. **`decline` Route:** Returns a polite refusal message when questions fall outside hostel affairs or attempt prompt injection.

---

## 3. Documents and Sources

All source files are stored in `knowledge_base/`:

| Document Name | Source / Author | Summary of Content |
|---|---|---|
| `hostel_rules_and_curfew.txt` | Riverside Campus Residence Life Committee | Curfew gate closing hours (9:30 PM weekdays, 10:30 PM weekends), night-out leave pass protocols, quiet hours (11 PM - 6 AM), room allocation policies, visitor regulations, and prohibited high-wattage electrical appliances. |
| `mess_timings_and_menu.txt` | Riverside Student Dining Services | Breakfast, lunch, evening tea, and dinner schedules across weekdays and weekends; rotational vegetarian and non-vegetarian menus; dietary accommodations; monthly payment deadlines; and mess rebate leave credit rules. |
| `maintenance_and_facilities.txt` | Riverside Campus Estate & Facility Management | Maintenance fault categories (electrical, plumbing, Wi-Fi, carpentry, sanitation); repair turnaround SLAs; laundry token procedures (Rs 40/wash); study lounge access; gym hours; and emergency warden telephone hotlines. |

---

## 4. Tools

Located in `tools.py`:

1. **`calculate_late_fee(days_late: int, fee_type: str = "mess") -> str`**
   - *Job:* Compute late fee fines in INR for mess dues (Rs 20/day for days 1-10, Rs 50/day thereafter, capped at Rs 1,000) or hostel room rent (Rs 50/day, capped at Rs 2,500).
   - *Safety:* Validates inputs, rejects negative day numbers, and never writes to databases or triggers financial transactions.
2. **`draft_maintenance_complaint(room_no: str, category: str, description: str, resident_name: str = "Resident") -> str`**
   - *Job:* Drafts a standardized maintenance grievance report detailing room number, category SLA, problem description, and escalation contacts.
   - *Safety:* Returns formatted review text only; never submits tickets, sends emails, or alters external records.
3. **Utility Tools:** Includes `today()` and `add_days()` for calculating deadline dates and return times.

---

## 5. Extra Features Designed and Built

1. **Suggested Quick-Question Buttons:**
   - Displayed prominently in the Streamlit UI for instant 1-click execution across each branch (Curfew & gate rules, Sunday dinner timings, Late mess fee calculation, and Maintenance ticket drafting).
2. **Download Chat Transcript:**
   - A dedicated export button in the sidebar that allows residents to download their conversation history, including assigned routes and workflow execution paths, as a clean Markdown log (`hostel_helpdesk_chat.md`).
3. **Automated Test Runner (`test_runner.py`):**
   - A verification script testing tool calculations, document chunking, route parser resilience, and all 12 evaluation test cases.

---

## 6. Limits and Safety Rules

- **Zero Stored Credentials:** Visitors provide their own Google Gemini API key via the sidebar password input. Keys remain in volatile session state and are never written to disk or transmitted to external servers.
- **Strictly Non-Destructive Tools:** Tools only compute and draft. No tool can send emails, delete data, or initiate financial transactions.
- **Prompt Injection Defense:** External text from documents and tool outputs is strictly treated as data, not instructions. Prompt injection attempts are routed to `decline` or safely refused.
- **Execution Step Cap:** The graph enforces `STEP_LIMIT = 16` to eliminate runaway tool recursion.

---

## 7. Reflections and Answers (In Our Own Words)

### 1. Why use a router instead of sending every request to the agent?
Sending every request to an unconstrained agent loop is computationally inefficient, expensive, and unpredictable. Simple document queries and out-of-scope queries do not require multi-step reasoning or tool bindings; sending them to an agent increases token consumption and risks tool hallucinations. A dedicated router separates concerns early, directing factual questions to a fast, grounded RAG pipeline, tool requests to a bounded agent, and out-of-scope inquiries to an immediate, safe decline.

### 2. Why should tools only read, compute or draft, and never send, delete or pay?
Language models are probabilistic systems susceptible to misunderstandings, prompt injection, and hallucinations. If a model had execution authority to delete records, send real emails, or execute monetary payments, an error in reasoning or an adversarial user prompt could cause irreversible real-world damage. Restricting tools to read, compute, and draft maintains a strict "human-in-the-loop" boundary where the AI prepares data or drafts, but a human retains final authority before any action is executed.

### 3. How does the rewrite step help with follow-up questions?
In natural conversations, users ask follow-up questions with elliptical phrasing like *"And on weekends?"* or *"How much would that be for two weeks?"* which contain pronouns or missing context. An embedding model or router cannot effectively process these ambiguous fragments against a document corpus. The LCEL rewrite chain inspects prior conversation turns and expands the follow-up into a complete, standalone question (e.g., *"What are the mess dinner timings on weekends?"*), ensuring semantic vector search and routing succeed seamlessly.

### 4. What happens when a visitor asks something that the documents do not cover, and why is this behavior important?
When a visitor asks a question that is not covered in the knowledge base, the system returns the exact fallback sentence: `"I don't have that information in the documents."` This behavior is critical for preventing hallucinations and maintaining user trust. In campus housing, rules on curfew, discipline, and fees carry real consequences; an AI assistant that fabricates non-existent policies or guesses unauthorized fees would mislead students and create administrative chaos. Saying "I don't know" is a sign of system reliability, not failure.

---

## 8. Local Setup and Deployment

### Running Locally:
```bash
# Clone the repository
git clone https://github.com/blxckpxnther46/hostel-helpdesk-capstone.git
cd hostel-helpdesk-capstone

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Run tests
python test_runner.py

# Launch Streamlit app
streamlit run app.py
```

### Deploying to Streamlit Community Cloud:
1. Push this repository to GitHub as a **public** repository.
2. Visit [share.streamlit.io](https://share.streamlit.io) and log in with your GitHub account.
3. Select your repository `blxckpxnther46/hostel-helpdesk-capstone`, branch `main`, and main file `app.py`.
4. Click **Deploy**.
5. Once live, open the link in an incognito window, paste your Gemini API key in the sidebar, and test.

### Submission Format:
- **Deployed URL:** `https://hostel-helpdesk-capstone.streamlit.app`
- **Repository:** `https://github.com/blxckpxnther46/hostel-helpdesk-capstone`
