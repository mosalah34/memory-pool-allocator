"""A fixed-block memory pool.

A pool of equal-size blocks cannot fragment: every free block is the same size,
so a request either fits or it does not. That is a good trade for firmware with a
known set of buffers, and a bad one for general allocation, which is why this is
a pool and not an allocator.

The model here is the accounting: how many blocks are in use, how high the water
mark got, and what happens at exhaustion. Pure Python, no dependencies, and no
claim about any real heap.
"""

from .pool import FixedPool, PoolError, PoolExhausted

__all__ = ["FixedPool", "PoolError", "PoolExhausted"]

__version__ = "0.1.0"
