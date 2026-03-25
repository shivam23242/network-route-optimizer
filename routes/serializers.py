"""
Serializers for REST API endpoints.

Serializers handle conversion between model instances and JSON representations.
They also provide validation for incoming request data.
"""
from rest_framework import serializers
from routes.models import Node, Edge, RouteHistory


class NodeSerializer(serializers.ModelSerializer):
    """
    Serializer for Node model.
    
    Handles creation and retrieval of network nodes with validation.
    """
    class Meta:
        model = Node
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def validate_name(self, value):
        """Validate node name is not empty"""
        if not value or not value.strip():
            raise serializers.ValidationError('Node name cannot be empty')
        return value.strip()


class EdgeSerializer(serializers.ModelSerializer):
    """
    Serializer for Edge model.
    
    Handles creation and retrieval of network connections.
    Converts between node IDs (database) and node names (API).
    """
    source = serializers.CharField(source='source.name', read_only=True)
    destination = serializers.CharField(source='destination.name', read_only=True)
    source_name = serializers.CharField(write_only=True, required=False)
    destination_name = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = Edge
        fields = ['id', 'source', 'destination', 'latency', 'created_at',
                  'source_name', 'destination_name']
        read_only_fields = ['id', 'created_at']
    
    def validate_latency(self, value):
        """Validate latency is positive"""
        if value is not None and value <= 0:
            raise serializers.ValidationError('Latency must be greater than 0')
        return value
    
    def validate(self, data):
        """Validate edge creation logic"""
        request = self.context.get('request')
        
        if request and request.method == 'POST':
            source_name = data.pop('source_name', None)
            destination_name = data.pop('destination_name', None)
            
            if not source_name or not destination_name:
                raise serializers.ValidationError(
                    'Both source_name and destination_name are required'
                )
            
            # Fetch nodes
            from django.core.exceptions import ObjectDoesNotExist
            try:
                source = Node.objects.get(name=source_name)
                destination = Node.objects.get(name=destination_name)
            except ObjectDoesNotExist:
                raise serializers.ValidationError(
                    'Source or destination node not found'
                )
            
            if source.id == destination.id:
                raise serializers.ValidationError(
                    'Source and destination cannot be the same node'
                )
            
            # Check for existing edge
            if Edge.objects.filter(source=source, destination=destination).exists():
                raise serializers.ValidationError(
                    'Edge between these nodes already exists'
                )
            
            data['source'] = source
            data['destination'] = destination
        
        return data


class RouteHistorySerializer(serializers.ModelSerializer):
    """
    Serializer for RouteHistory model.
    
    Presents route query results with all relevant information.
    """
    source = serializers.CharField(source='source.name', read_only=True)
    destination = serializers.CharField(source='destination.name', read_only=True)
    
    class Meta:
        model = RouteHistory
        fields = ['id', 'source', 'destination', 'path', 'total_latency', 'created_at']
        read_only_fields = fields


class RouteQuerySerializer(serializers.Serializer):
    """
    Serializer for route query requests.
    
    Validates the input parameters for finding shortest routes.
    """
    source = serializers.CharField(max_length=255)
    destination = serializers.CharField(max_length=255)
    
    def validate(self, data):
        """Validate that both nodes exist"""
        source_name = data.get('source')
        destination_name = data.get('destination')
        
        try:
            Node.objects.get(name=source_name)
            Node.objects.get(name=destination_name)
        except Node.DoesNotExist:
            raise serializers.ValidationError(
                'Source or destination node not found'
            )
        
        return data


class ShortestRouteResponseSerializer(serializers.Serializer):
    """
    Serializer for shortest route response.
    
    Presents the result of a successful route query.
    """
    total_latency = serializers.FloatField()
    path = serializers.ListField(child=serializers.CharField())
