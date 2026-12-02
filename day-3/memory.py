"""Durable memory across conversations, stored in Context Hub.

/memories/agent/ is shared by every customer, for store-wide lessons. Writes
there pause for review (see agent.py).
/memories/user/ belongs to whoever is calling (identity.py works out who), so
one shopper never sees another's notes.
"""

from managed_deepagents import MemoryLayer, define_memory

memory = define_memory(agent=MemoryLayer(), user=MemoryLayer())
