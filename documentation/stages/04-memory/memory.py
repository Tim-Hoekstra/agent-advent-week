"""Durable memory across conversations, stored in Context Hub.

/memories/agent/ is shared by every customer, for store-wide lessons. There is
no per-user layer: customers never need Tinsel to remember them personally.
"""

from managed_deepagents import MemoryLayer, define_memory

memory = define_memory(agent=MemoryLayer())
