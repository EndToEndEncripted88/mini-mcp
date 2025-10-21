import time
import requests
import streamlit as st

SERVER = "http://127.0.0.1:8000"

st.set_page_config(page_title="Mini-MCP Map")
st.title("Agents communication map")

status = st.empty()
placeholder = st.empty()
st.caption("Updates every 1.5s")

while True:
    try:
        g = requests.get(f"{SERVER}/graph", timeout=3).json()
        nodes = {n.get("id"): n for n in g.get("nodes", [])}
        edges = g.get("edges", [])

        if not nodes:
            status.info("No agents yet. Start the agents to populate the graph.")
            placeholder.empty()
        else:
            status.empty()
            lines = [
                "digraph G {",
                "rankdir=LR;",
                'node [shape=box, style=filled];'
            ]
            for n in nodes.values():
                lines.append(f'"{n["id"]}" [label="{n["id"]}\\n({n["role"]})"];')
            for e in edges:
                lines.append(f'"{e["source"]}" -> "{e["target"]}" [label="{e["weight"]}"];')
            lines.append("}")
            placeholder.graphviz_chart("\n".join(lines))
    except Exception:
        status.error(f"Cannot reach server at {SERVER}. Is it running?")
        placeholder.empty()
    time.sleep(1.5)
