from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
from fastapi.middleware.cors import CORSMiddleware
from collections import defaultdict, deque

app = FastAPI()

# Enable CORS for frontend (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # allow all origins
    allow_methods=["*"],    # allow all methods
    allow_headers=["*"],    # allow all headers
)


# ----- Data Model -----
class Pipeline(BaseModel):
    nodes: List[Dict]
    edges: List[Dict]


# ----- Utility: DAG Checker -----
def is_dag(nodes, edges):
    graph = defaultdict(list)
    indegree = defaultdict(int)

    # Build graph & indegree map
    for edge in edges:
        src = edge.get("source")
        tgt = edge.get("target")

        if src is None or tgt is None:
            continue

        graph[src].append(tgt)
        indegree[tgt] += 1

    # Queue: nodes with no incoming edges
    queue = deque([
        node["id"] for node in nodes if indegree[node["id"]] == 0
    ])

    visited = 0

    # Kahn's Algorithm
    while queue:
        node = queue.popleft()
        visited += 1

        for neighbor in graph[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                queue.append(neighbor)

    return visited == len(nodes)


# ----- Main API Endpoint -----
@app.post("/pipelines/parse")
def parse_pipeline(pipeline: Pipeline):

    nodes = pipeline.nodes
    edges = pipeline.edges

    num_nodes = len(nodes)
    num_edges = len(edges)

    # Log incoming data (for debugging)
    print("---- Received Pipeline ----")
    print("Nodes:", num_nodes)
    print("Edges:", num_edges)
    print("---------------------------")

    dag_status = is_dag(nodes, edges)

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": dag_status
    }
