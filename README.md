# Repair visit assistant
Anurag Jaiswal · Shramii AI/ML internship

[Download the 3-minute demo](https://raw.githubusercontent.com/prem151105/repair-visit-agent/main/demo.mp4) · [Successful confirmation](https://aws.smith.langchain.com/public/a39941ec-eb38-48c7-8c15-348d3401cbd6/r) · [Invalid-key failure](https://aws.smith.langchain.com/public/c69d12f7-1cbe-4285-9555-ce57ed499d31/r)

A text simulation for ten booked homes, three technicians and four waiting customers. All records and prices are fictional. No telephone calls are placed.

## Run
Use Python 3.11–3.13 from the repository root. Create a virtual environment with `python -m venv .venv`, then activate it with `.venv\Scripts\Activate.ps1` on Windows or `source .venv/bin/activate` on macOS/Linux.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python agent.py
```

For a hands-on call run `python simulate.py`. Try key 1, then `Fridge leaking, City Mall, 09` and `inspection fee`. The sandbox appends to sandbox.jsonl and keeps its own schedule in memory.

Read results.json for full transcripts and reasons. Edit CASES in agent.py to simulate a new day. Each tuple contains the original hour (empty for waitlist), key (empty for no answer), reply and optional FAQ question. The fixed replay deliberately repeats the same events each run.

## Flow
```mermaid
flowchart LR
    A[Call and log key] -->|1 or 3| B[Collect details]
    B --> F[Retrieve FAQ and validate JSON]
    F --> D[Decide]
    A -->|2, invalid or timeout| D
    D -->|clear and available| S[Reserve]
    D -->|exception| H[Human queue]
    D -->|cancel| C[Release]
    S --> N[Next booking then waitlist]
    H --> N
    C --> N
```

LangGraph passes the schedule between calls. A handoff saves a flagged case for a coordinator. The simulation treats unverified appointments as unready for dispatch. Only exact requested hours are assigned, in input order, to the first free technician. This can give Asha more work. There is no travel model, alternate-day booking or live callback service.

**Language modes.** Offline mode accepts three comma-separated phrases, e.g. `पंखा बंद है, मंदिर के पास, सुबह 9 बजे`. It uses explicit patterns for hazards, contradictions and opt-outs. Set USE_LLM=1 and supply OPENAI_API_KEY in the environment for free-form LangChain extraction. A ChatPromptTemplate supplies the reply and retrieved evidence to gpt-4o-mini with a Pydantic schema. Model calls can incur charges. The small lexical retriever matches curated questions such as “What is the inspection fee?” or “filter price”. Offline answers quote the retrieved text directly. Model mode passes the matched fact as context and returns the stored wording directly. Unknown questions go to review. Neither mode covers all paraphrases. See training.jsonl for ten labeled examples.

## Persistence
For local Docker setup run `docker compose up -d`. After both services start, use the following in PowerShell. On Unix use `export NAME=value` instead.

```powershell
$env:DATABASE_URL="postgresql://postgres:demo@127.0.0.1:5432/repair"
$env:MONGO_URL="mongodb://127.0.0.1:27017"
python agent.py
```
Use dedicated empty demo databases. Set DATABASE_URL to a PostgreSQL connection URI and MONGO_URL to a MongoDB URI, then run `python agent.py` again. Both variables are required for persistence. Set the PostgreSQL session time zone to Asia/Kolkata. The batch replaces tomorrow’s schedule and appends call history. Use a fresh database for a clean replay.

PostgreSQL enforces relationships and uniqueness across customers, visits, waiting list, responses, technicians and assignments. The transaction serializes demo writers and the primary key rejects repeated technician hours. See schema.sql and run schedule.sql in psql. MongoDB keeps variable-length conversations and evolving JSON details together with each decision. In mongosh run:

```js
use repair
db.calls.findOne({customer: 1})
db.calls.find({human: true}, {_id: 0, customer: 1, status: 1, reason: 1})
```

The two writes are separate. A MongoDB outage after SQL commit needs reconciliation. [Integration design](integration.html) describes a production outbox, consent checks, APIs and failure recovery.

## Eight scenarios
|Home|Input|Outcome|
|---|---|---|
|04|7|Invalid key, review|
|05|Silence|Unanswered, review|
|06|Confirms then unavailable|Conflicting instructions, no dispatch|
|07|Maybe after lunch|Clarify exact hour|
|08|Requests 09:00|All three occupied, request alternative|
|09|Burning smell|Urgent handoff|
|10|Repair cost|No quote in FAQ, human estimate|
|11|Do not call again|Persist suppression and review|

Homes 01–03 take 09:00. Homes 12–14 fill 11:00, 14:00 and 16:00. The tests also cover cancellation and a successful time change.

## LangSmith
The two public traces at the top are hosted examples. To reproduce them, set LANGSMITH_ENDPOINT to your workspace API host. The linked examples used https://aws.api.smith.langchain.com.
Set LANGSMITH_API_KEY in the environment and run `python traces.py`. It prints two private run links. Set SHARE_TRACES=1 to create public links for these mock runs. The second wrapper marks the invalid-key business outcome as an error for inspection. The graph itself handles it normally. No provider failure is implied.

