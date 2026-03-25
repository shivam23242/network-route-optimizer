# Network Route Optimizer

This is a small Django REST API for managing a network graph and finding the shortest route between two nodes using Dijkstra's algorithm.

Base URL:

```text
http://localhost:8000
```

## Setup

```bash
cd network-route-optimizer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Project Flow

Request flow is:

```text
views -> services -> repositories -> models
```

This keeps the views small and pushes logic into simpler reusable functions.

## API List

- `POST /nodes`
- `GET /nodes`
- `POST /edges`
- `GET /edges`
- `POST /routes/shortest`
- `GET /routes/history`
- `DELETE /nodes/{id}` 
- `DELETE /edges/{id}` 

## API Examples

### 1. Create Node

Request:

```bash
curl -X POST http://localhost:8000/nodes \
  -H "Content-Type: application/json" \
  -d '{"name":"ServerA"}'
```

Response:

```json
{
  "id": 1,
  "name": "ServerA"
}
```

Possible error:

```json
{
  "error": "Name is required"
}
```

### 2. List Nodes

Request:

```bash
curl http://localhost:8000/nodes
```

Response:

```json
[
  {
    "id": 1,
    "name": "ServerA"
  },
  {
    "id": 2,
    "name": "ServerB"
  }
]
```

### 3. Create Edge

Request:

```bash
curl -X POST http://localhost:8000/edges \
  -H "Content-Type: application/json" \
  -d '{"source":"ServerA","destination":"ServerB","latency":12.5}'
```

Response:

```json
{
  "id": 1,
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

Possible errors:

```json
{
  "error": "Source or destination node not found"
}
```

```json
{
  "error": "Duplicate edge"
}
```

### 4. List Edges

Request:

```bash
curl http://localhost:8000/edges
```

Response:

```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerB",
    "latency": 12.5
  }
]
```

### 5. Get Shortest Route

Request:

```bash
curl -X POST http://localhost:8000/routes/shortest \
  -H "Content-Type: application/json" \
  -d '{"source":"ServerA","destination":"ServerD"}'
```

Response:

```json
{
  "total_latency": 23.4,
  "path": ["ServerA", "ServerB", "ServerD"]
}
```

No path response:

```json
{
  "error": "No path exists between ServerA and ServerD"
}
```

Invalid nodes response:

```json
{
  "error": "Invalid or non-existent nodes"
}
```

### 6. Get Route History

Request:

```bash
curl http://localhost:8000/routes/history
```

Response:

```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"],
    "created_at": "2026-02-20T14:32:00Z"
  }
]
```

Filtered request:

```bash
curl "http://localhost:8000/routes/history?source=ServerA&destination=ServerD&limit=5"
```

### 7. Delete Node

Request:

```bash
curl -X DELETE http://localhost:8000/nodes/1
```

Response:

```json
{
  "message": "Node deleted successfully"
}
```

### 8. Delete Edge

Request:

```bash
curl -X DELETE http://localhost:8000/edges/1
```

Response:

```json
{
  "message": "Edge deleted successfully"
}
```



## Algorithm

Shortest path is calculated using Dijkstra's algorithm in [routes/utils.py](/Users/shivammiglani/Documents/leegality/network-route-optimizer/routes/utils.py).

It uses:
- a priority queue with `heapq`
- adjacency data built from saved edges
- parent tracking to rebuild the final path
