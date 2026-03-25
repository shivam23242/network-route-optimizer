"""
Database models for Network Route Optimizer.

Models represent the core entities:
- Node: A network node/server in the topology
- Edge: A connection between two nodes with associated latency
- RouteHistory: Records of route queries for history tracking
"""
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Node(models.Model):
    """
    Represents a network node or server.
    
    Each node has a unique name that identifies it in the network topology.
    The name field is indexed for fast lookups.
    """
    name = models.CharField(
        max_length=255,
        unique=True,
        db_index=True,
        help_text='Unique identifier for the node (e.g., ServerA, ServerB)'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text='Timestamp when the node was created'
    )
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return self.name
    
    def clean(self):
        """Validate node data"""
        if not self.name or not self.name.strip():
            raise ValidationError({'name': 'Node name cannot be empty'})
        self.name = self.name.strip()


class Edge(models.Model):
    """
    Represents a directed network connection between two nodes.
    
    An edge from source to destination has associated latency.
    Multiple edges between different node pairs are allowed.
    Self-loops are not allowed.
    """
    source = models.ForeignKey(
        Node,
        on_delete=models.CASCADE,
        related_name='outgoing_edges',
        help_text='Source node of the connection'
    )
    destination = models.ForeignKey(
        Node,
        on_delete=models.CASCADE,
        related_name='incoming_edges',
        help_text='Destination node of the connection'
    )
    latency = models.FloatField(
        help_text='Network latency in milliseconds (must be > 0)'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )
    
    class Meta:
        ordering = ['created_at']
        unique_together = ['source', 'destination']
        indexes = [
            models.Index(fields=['source', 'destination']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f'{self.source.name} -> {self.destination.name} ({self.latency}ms)'
    
    def clean(self):
        """Validate edge data"""
        errors = {}
        
        if self.latency is not None and self.latency <= 0:
            errors['latency'] = 'Latency must be greater than 0'
        
        if self.source and self.destination and self.source.id == self.destination.id:
            errors['destination'] = 'Source and destination cannot be the same node'
        
        if errors:
            raise ValidationError(errors)


class RouteHistory(models.Model):
    """
    Records historical route queries for analytics and audit.
    
    Stores each successful route query including the path taken,
    total latency, and timestamp for historical analysis.
    """
    source = models.ForeignKey(
        Node,
        on_delete=models.CASCADE,
        related_name='route_queries_as_source',
        help_text='Source node of the query'
    )
    destination = models.ForeignKey(
        Node,
        on_delete=models.CASCADE,
        related_name='route_queries_as_destination',
        help_text='Destination node of the query'
    )
    path = models.JSONField(
        help_text='List of node names representing the path'
    )
    total_latency = models.FloatField(
        help_text='Total latency of the entire path'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text='Timestamp of the query'
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['source', 'destination']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['source', '-created_at']),
            models.Index(fields=['destination', '-created_at']),
        ]
    
    def __str__(self):
        return f'Route from {self.source.name} to {self.destination.name}'
