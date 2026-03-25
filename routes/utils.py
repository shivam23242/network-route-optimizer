import heapq

from routes.models import Node
from routes.repositories import get_adjacency_map, get_node_by_name


def find_shortest_path(source_name, destination_name):
    """Return shortest path and total latency."""
    source_node = get_node_by_name(source_name)
    destination_node = get_node_by_name(destination_name)

    if not source_node or not destination_node:
        return None

    if source_node.id == destination_node.id:
        return [source_name], 0.0

    adjacency_map = get_adjacency_map()
    all_nodes = list(Node.objects.all())

    distances = {node.id: float('inf') for node in all_nodes}
    parents = {node.id: None for node in all_nodes}
    node_names = {node.id: node.name for node in all_nodes}

    distances[source_node.id] = 0
    queue = [(0, source_node.id)]
    visited = set()

    while queue:
        current_distance, current_node_id = heapq.heappop(queue)

        if current_node_id in visited:
            continue

        visited.add(current_node_id)

        if current_node_id == destination_node.id:
            break

        for neighbor_id, latency in adjacency_map.get(current_node_id, []):
            new_distance = current_distance + latency

            if new_distance < distances[neighbor_id]:
                distances[neighbor_id] = new_distance
                parents[neighbor_id] = current_node_id
                heapq.heappush(queue, (new_distance, neighbor_id))

    if distances[destination_node.id] == float('inf'):
        return None

    path = []
    current_id = destination_node.id

    while current_id is not None:
        path.append(node_names[current_id])
        current_id = parents[current_id]

    path.reverse()
    return path, distances[destination_node.id]
