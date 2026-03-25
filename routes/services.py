from django.utils.dateparse import parse_datetime

from routes import repositories
from routes.utils import find_shortest_path


def get_nodes():
    # Return all saved nodes.
    return repositories.list_nodes()


def add_node(name):
    # Clean the input before checking or saving
    name = str(name or '').strip()
    if not name:
        return None, 'Name is required'

    if repositories.get_node_by_name(name):
        return None, 'Name already exists'

    node = repositories.create_node(name)
    return node, None


def remove_node(node_id):
    return repositories.delete_node(node_id)


def get_edges():
    # Return all saved edges
    return repositories.list_edges()


def add_edge(source_name, destination_name, latency):
    # Clean incoming values first
    source_name = str(source_name or '').strip()
    destination_name = str(destination_name or '').strip()

    if not source_name or not destination_name:
        return None, 'Source and destination are required'

    try:
        latency = float(latency)
    except (TypeError, ValueError):
        return None, 'Latency must be a number'

    if latency <= 0:
        return None, 'Latency must be greater than 0'

    source_node = repositories.get_node_by_name(source_name)
    destination_node = repositories.get_node_by_name(destination_name)

    if not source_node or not destination_node:
        return None, 'Source or destination node not found'

    if source_node.id == destination_node.id:
        return None, 'Source and destination cannot be the same node'

    if repositories.get_edge_by_nodes(source_node.id, destination_node.id):
        return None, 'Duplicate edge'

    # Save the edge only after all checks pass
    edge = repositories.create_edge(source_node, destination_node, latency)
    return edge, None


def remove_edge(edge_id):
    return repositories.delete_edge(edge_id)


def get_shortest_route(source_name, destination_name):
    # Validate names before running the path search
    source_name = str(source_name or '').strip()
    destination_name = str(destination_name or '').strip()

    if not source_name or not destination_name:
        return None, 'Source and destination are required', 400

    source_node = repositories.get_node_by_name(source_name)
    destination_node = repositories.get_node_by_name(destination_name)

    if not source_node or not destination_node:
        return None, 'Invalid or non-existent nodes', 400

    #finding the shortest path   
    result = find_shortest_path(source_name, destination_name)
    if result is None:
        return None, f'No path exists between {source_name} and {destination_name}', 404

    path, total_latency = result
    # Keep a history of successful route lookups
    repositories.create_route_history(source_node, destination_node, path, total_latency)

    return {
        'total_latency': total_latency,
        'path': path,
    }, None, 200


def get_route_history(source_name, destination_name, date_from, date_to, limit):
    # Start with all history and apply filters only if they are present
    records = repositories.list_route_history()

    source_name = str(source_name or '').strip()
    destination_name = str(destination_name or '').strip()

    if source_name:
        records = records.filter(source__name=source_name)

    if destination_name:
        records = records.filter(destination__name=destination_name)

    if date_from:
        parsed_date_from = parse_datetime(date_from)
        if parsed_date_from is None:
            return None, 'date_from must be a valid ISO datetime'
        records = records.filter(created_at__gte=parsed_date_from)

    if date_to:
        parsed_date_to = parse_datetime(date_to)
        if parsed_date_to is None:
            return None, 'date_to must be a valid ISO datetime'
        records = records.filter(created_at__lte=parsed_date_to)

    if limit:
        try:
            limit = int(limit)
        except ValueError:
            return None, 'limit must be an integer'

        if limit <= 0:
            return None, 'limit must be greater than 0'

        records = records[:limit]

    return records, None
