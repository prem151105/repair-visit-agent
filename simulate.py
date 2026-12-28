"""Interactive sandbox. Records each call locally, without changing the demo schedule."""
import json
from agent import ASK, MENU, graph

schedule = {}
with open("sandbox.jsonl", "a", encoding="utf8") as log:
    for customer in range(1, 15):
        print(f"Home {customer} |", MENU)
        key = input("Key (Enter for no answer, q to exit): ").strip()
        if key == "q":
            break
        reply = question = ""
        if key in ("1", "3"):
            print(ASK)
            reply = input("Reply: ")
            question = input("Optional FAQ question: ")
        row = graph.invoke(dict(customer=customer, key=key, reply=reply,
                                question=question, schedule=schedule))
        schedule = row.pop("schedule")
        print(*row["transcript"][2:], sep="\n")
        print(row.get("details", {}), row["reason"])
        log.write(json.dumps(row, ensure_ascii=False) + "\n")
        log.flush()
