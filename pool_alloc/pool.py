"""A pool of fixed-size blocks.

Handles are block indices. A handle that has been freed can be handed out again,
so a stale handle may point at somebody else's block: keeping a freed handle and
using it later is the caller's bug, and this pool does not hide it. What it does
catch is freeing the same block twice and freeing a handle that was never
allocated.
"""

from __future__ import annotations

from typing import Dict, List, Optional


class PoolError(Exception):
    """Base class for pool errors."""


class PoolExhausted(PoolError):
    """Raised when no block is free."""


class FixedPool:
    """``block_count`` blocks of ``block_size`` bytes."""

    def __init__(self, block_size: int, block_count: int) -> None:
        if block_size < 1:
            raise ValueError("block_size must be >= 1")
        if block_count < 1:
            raise ValueError("block_count must be >= 1")
        self.block_size = int(block_size)
        self.block_count = int(block_count)
        self._in_use: List[bool] = [False] * self.block_count
        self._high_water = 0
        self._allocations = 0
        self._frees = 0

    # -- description -------------------------------------------------------

    @property
    def capacity_bytes(self) -> int:
        return self.block_size * self.block_count

    @property
    def used_blocks(self) -> int:
        return sum(1 for flag in self._in_use if flag)

    @property
    def free_blocks(self) -> int:
        return self.block_count - self.used_blocks

    @property
    def used_bytes(self) -> int:
        return self.used_blocks * self.block_size

    @property
    def high_water_blocks(self) -> int:
        """The most blocks that have ever been in use at the same time."""
        return self._high_water

    @property
    def high_water_bytes(self) -> int:
        return self._high_water * self.block_size

    # -- allocation --------------------------------------------------------

    def alloc(self) -> int:
        """Take a block, returning its handle. Raises when the pool is empty."""
        for index, flag in enumerate(self._in_use):
            if not flag:
                self._in_use[index] = True
                self._allocations += 1
                used = self.used_blocks
                if used > self._high_water:
                    self._high_water = used
                return index
        raise PoolExhausted(
            "no free block in a pool of %d x %d bytes"
            % (self.block_count, self.block_size)
        )

    def free(self, handle: int) -> None:
        """Return a block to the pool."""
        handle = int(handle)
        if handle < 0 or handle >= self.block_count:
            raise PoolError(
                "handle %d is not in 0..%d" % (handle, self.block_count - 1)
            )
        if not self._in_use[handle]:
            raise PoolError("block %d is not in use" % (handle,))
        self._in_use[handle] = False
        self._frees += 1

    def in_use(self, handle: int) -> bool:
        handle = int(handle)
        if handle < 0 or handle >= self.block_count:
            raise PoolError(
                "handle %d is not in 0..%d" % (handle, self.block_count - 1)
            )
        return self._in_use[handle]

    def reset(self) -> None:
        """Free everything, keeping the high-water mark and the counters."""
        self._in_use = [False] * self.block_count

    # -- reporting ---------------------------------------------------------

    def stats(self) -> Dict[str, int]:
        return {
            "block_size": self.block_size,
            "block_count": self.block_count,
            "capacity_bytes": self.capacity_bytes,
            "used_blocks": self.used_blocks,
            "free_blocks": self.free_blocks,
            "used_bytes": self.used_bytes,
            "high_water_blocks": self.high_water_blocks,
            "high_water_bytes": self.high_water_bytes,
            "allocations": self._allocations,
            "frees": self._frees,
        }

    def __repr__(self) -> str:
        return "FixedPool(block_size=%d, block_count=%d, used=%d)" % (
            self.block_size,
            self.block_count,
            self.used_blocks,
        )
