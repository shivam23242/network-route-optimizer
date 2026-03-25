from rest_framework.decorators import api_view
from rest_framework.response import Response

from routes import services


def node_data(node):
    return {
        'id': node.id,
        'name': node.name,
    }


def edge_data(edge):
    return {
        'id': edge.id,
        'source': edge.source.name,
        'destination': edge.destination.name,
        'latency': edge.latency,
    }


def history_data(item):
    created_at = item.created_at.isoformat()
    if created_at.endswith('+00:00'):
        created_at = created_at.replace('+00:00', 'Z')

    return {
        'id': item.id,
        'source': item.source.name,
        'destination': item.destination.name,
        'total_latency': item.total_latency,
        'path': item.path,
        'created_at': created_at,
    }


def error_response(message, status_code):
    return Response({'error': message}, status=status_code)


@api_view(['GET', 'POST'])
def nodes(request):
    if request.method == 'GET':
        all_nodes = services.get_nodes()
        nodes_data = [node_data(node) for node in all_nodes]
        return Response(nodes_data, status=200)

    node, error = services.add_node(request.data.get('name'))
    if error:
        return error_response(error, 400)

    return Response(node_data(node), status=201)


@api_view(['DELETE'])
def delete_node(request, node_id):
    if not services.remove_node(node_id):
        return error_response('Node not found', 404)

    return Response({'message': 'Node deleted successfully'}, status=200)


@api_view(['GET', 'POST'])
def edges(request):
    if request.method == 'GET':
        all_edges = services.get_edges()
        return Response([edge_data(edge) for edge in all_edges], status=200)

    edge, error = services.add_edge(
        request.data.get('source'),
        request.data.get('destination'),
        request.data.get('latency'),
    )
    if error:
        return error_response(error, 400)

    return Response(edge_data(edge), status=201)


@api_view(['DELETE'])
def delete_edge(request, edge_id):
    if not services.remove_edge(edge_id):
        return error_response('Edge not found', 404)

    return Response({'message': 'Edge deleted successfully'}, status=200)


@api_view(['POST'])
def shortest_route(request):
    result, error, status_code = services.get_shortest_route(
        request.data.get('source'),
        request.data.get('destination'),
    )
    if error:
        return error_response(error, status_code)

    return Response(result, status=200)


@api_view(['GET'])
def route_history(request):
    records, error = services.get_route_history(
        request.query_params.get('source'),
        request.query_params.get('destination'),
        request.query_params.get('date_from'),
        request.query_params.get('date_to'),
        request.query_params.get('limit'),
    )
    if error:
        return error_response(error, 400)

    return Response([history_data(item) for item in records], status=200)
