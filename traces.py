"""Run two isolated mock calls. Share only these runs when explicitly requested."""
import os
import time
from langsmith.utils import LangSmithNotFoundError
from langsmith import Client, tracing_context
from langchain_core.tracers.langchain import wait_for_all_tracers
from agent import graph, CASES

client = Client()
for i in (1, 4):
    original, key, reply, question = CASES[i-1]
    with tracing_context(enabled=True, project_name="repair-demo"):
        from langsmith import trace
        try:
            with trace("Confirm visit" if i == 1 else "Invalid input",
                       inputs={"key": key}, client=client) as span:
                rid = span.id
                row = graph.invoke(dict(customer=i, original=original, key=key,
                                        reply=reply, question=question, schedule={}))
                if row["human"]:
                    raise ValueError(row["reason"])
                span.end(outputs=row)
        except ValueError as err:
            print("Business failure recorded by demo wrapper:", err)
    wait_for_all_tracers()
    client.flush()
    for attempt in range(10):
        try:
            run = client.read_run(rid)
            print(run.name, run.status, run.url)
            break
        except LangSmithNotFoundError:
            if attempt == 9:
                raise
            time.sleep(2)
    if os.getenv("SHARE_TRACES") == "1":
        print(client.share_run(rid))

