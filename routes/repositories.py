from routes.models import Edge, Node, RouteHistory


def list_nodes():
    # Nodes are shown in the order they were added
    return Node.objects.order_by('id')


def get_node_by_id(node_id):
    return Node.objects.filter(id=node_id).first()


def get_node_by_name(name):
    return Node.objects.filter(name=name).first()


def create_node(name):
    return Node.objects.create(name=name)


def delete_node(node_id):
    deleted_count, _ = Node.objects.filter(id=node_id).delete()
    return deleted_count > 0


def list_edges():
    return Edge.objects.select_related('source', 'destination').order_by('id')


def get_edge_by_id(edge_id):
    return Edge.objects.select_related('source', 'destination').filter(id=edge_id).first()


def get_edge_by_nodes(source_id, destination_id):
    return Edge.objects.filter(source_id=source_id, destination_id=destination_id).first()


def create_edge(source, destination, latency):
    return Edge.objects.create(source=source, destination=destination, latency=latency)


def delete_edge(edge_id):
    deleted_count, _ = Edge.objects.filter(id=edge_id).delete()
    return deleted_count > 0


def create_route_history(source, destination, path, total_latency):
    return RouteHistory.objects.create(
        source=source,
        destination=destination,
        path=path,
        total_latency=total_latency,
    )


def list_route_history():
    # Show latest route searches first
    return RouteHistory.objects.select_related('source', 'destination').order_by('-created_at')


def get_adjacency_map():
    adjacency_map = {}

    for node in Node.objects.only('id'):
        adjacency_map[node.id] = []

    for edge in Edge.objects.select_related('source', 'destination'):
        adjacency_map[edge.source_id].append((edge.destination_id, edge.latency))

    return adjacency_map
