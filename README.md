# Network Route Optimizer

This project is a simple Django API where you can create nodes and edges, then find the shortest path between two nodes based on latency.


## Steps To Setup

1. Clone the repository

```bash
git clone https://github.com/shivam23242/network-route-optimizer.git
```

2. Move into the project folder

```bash
cd network-route-optimizer
```

3. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

4. Install dependencies

```bash
pip3 install -r requirements.txt
```

5. Apply migrations

```bash
python3 manage.py migrate
```

6. Start the server

```bash
python3 manage.py runserver
```


## Project Flow

Request flow is:

```text
views -> services -> repositories -> models
```



## API List

- `POST /nodes` - create a new node
- `GET /nodes` - list all nodes
- `POST /edges` - create a new edge between two nodes
- `GET /edges` - list all edges
- `POST /routes/shortest` - find the shortest route between two nodes
- `GET /routes/history` - list previous shortest route searches
- `DELETE /nodes/{id}` - delete a node
- `DELETE /edges/{id}` - delete an edge

## Sample API's Examples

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
