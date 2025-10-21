from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, List, Tuple
from datetime import datetime
from threading import Lock

app = FastAPI(title="Mini-MCP")

lock = Lock()
agents: Dict[str, dict] = {}   # {agent_id: {"role": str, "since": iso}}
messages: List[dict] = []      # [{"src": id, "dst": id|"all", "text": str, "ts": iso}]

class RegisterBody(BaseModel):
    agent_id: str
    role: str

class MessageBody(BaseModel):
    src: str
    dst: str          # other agent id or "all"
    text: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/register")
def register(body: RegisterBody):
    with lock:
        agents[body.agent_id] = {"role": body.role, "since": datetime.utcnow().isoformat()}
    return {"ok": True, "agents": agents}

@app.get("/agents")
def list_agents():
    return agents

@app.post("/message")
def post_message(body: MessageBody):
    with lock:
        msg = {
            "src": body.src,
            "dst": body.dst,
            "text": body.text,
            "ts": datetime.utcnow().isoformat()
        }
        messages.append(msg)
    return {"ok": True, "count": len(messages)}

@app.get("/messages")
def get_messages(since: int = 0):
    with lock:
        return {"from_index": since, "to_index": len(messages), "items": messages[since:]}

@app.get("/graph")
def graph():
    with lock:
        edge_count: Dict[Tuple[str, str], int] = {}
        for m in messages:
            if m["dst"] == "all":
                for aid in agents.keys():
                    if aid == m["src"]:
                        continue
                    k = (m["src"], aid)
                    edge_count[k] = edge_count.get(k, 0) + 1
            else:
                k = (m["src"], m["dst"])
                edge_count[k] = edge_count.get(k, 0) + 1
        nodes = [{"id": a, "role": info["role"]} for a, info in agents.items()]
        edges = [{"source": s, "target": t, "weight": w} for (s, t), w in edge_count.items()]
    return {"nodes": nodes, "edges": edges}

