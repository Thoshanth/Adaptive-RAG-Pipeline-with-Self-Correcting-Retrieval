"""Fallback storage for when Redis/Valkey is not available."""

import json
from typing import List, Dict, Optional


class InMemoryStorage:
    """
    In-memory storage fallback when Redis/Valkey is not available.
    Note: Data will be lost when the application restarts.
    """
    
    def __init__(self):
        self._data: Dict[str, str] = {}
        self._sets: Dict[str, set] = {}
        print("⚠️  Using in-memory storage (data won't persist)")
    
    def set(self, key: str, value: str):
        """Set a key-value pair."""
        self._data[key] = value
    
    def get(self, key: str) -> Optional[bytes]:
        """Get value by key."""
        value = self._data.get(key)
        if value:
            return value.encode('utf-8')
        return None
    
    def sadd(self, key: str, *values):
        """Add values to a set."""
        if key not in self._sets:
            self._sets[key] = set()
        for value in values:
            self._sets[key].add(value)
    
    def smembers(self, key: str) -> set:
        """Get all members of a set."""
        members = self._sets.get(key, set())
        return {m.encode('utf-8') if isinstance(m, str) else m for m in members}
    
    def delete(self, *keys):
        """Delete keys."""
        for key in keys:
            self._data.pop(key, None)
            self._sets.pop(key, None)
    
    def pipeline(self):
        """Return a pipeline object (simplified)."""
        return InMemoryPipeline(self)


class InMemoryPipeline:
    """Pipeline for batch operations."""
    
    def __init__(self, storage: InMemoryStorage):
        self.storage = storage
        self.commands = []
    
    def set(self, key: str, value: str):
        self.commands.append(('set', key, value))
        return self
    
    def sadd(self, key: str, value):
        self.commands.append(('sadd', key, value))
        return self
    
    def delete(self, key: str):
        self.commands.append(('delete', key))
        return self
    
    def execute(self):
        """Execute all queued commands."""
        for cmd in self.commands:
            if cmd[0] == 'set':
                self.storage.set(cmd[1], cmd[2])
            elif cmd[0] == 'sadd':
                self.storage.sadd(cmd[1], cmd[2])
            elif cmd[0] == 'delete':
                self.storage.delete(cmd[1])
        self.commands = []
        return [None] * len(self.commands)


def get_storage_client(host: str = "localhost", port: int = 6379, db: int = 0, password: str = ""):
    """
    Get storage client with fallback to in-memory storage.
    
    Args:
        host: Redis/Valkey host
        port: Redis/Valkey port
        db: Database number
        password: Redis/Valkey password (optional)
        
    Returns:
        Redis client or InMemoryStorage fallback
    """
    try:
        import redis
        client = redis.Redis(
            host=host, 
            port=port, 
            db=db, 
            password=password if password else None,
            decode_responses=False
        )
        # Test connection
        client.ping()
        print(f"✅ Connected to Redis/Valkey at {host}:{port}")
        return client
    except (ImportError, Exception) as e:
        print(f"⚠️  Redis/Valkey not available: {e}")
        print("   Using in-memory storage (data won't persist)")
        return InMemoryStorage()
