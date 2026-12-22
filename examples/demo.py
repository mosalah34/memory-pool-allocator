"""Take a fixed pool through allocation, reuse and exhaustion.

The sizes are made up for the example; the accounting is the point.

Run with:  python examples/demo.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pool_alloc import FixedPool, PoolExhausted

BLOCK_SIZE = 128
BLOCK_COUNT = 8


def line(pool, label):
    print(
        "  %-34s used %d blocks (%d bytes), free %d"
        % (label, pool.used_blocks, pool.used_bytes, pool.free_blocks)
    )


def main():
    pool = FixedPool(block_size=BLOCK_SIZE, block_count=BLOCK_COUNT)
    print(
        "Pool: %d blocks x %d bytes = %d bytes"
        % (pool.block_count, pool.block_size, pool.capacity_bytes)
    )
    print()

    handles = [pool.alloc() for _ in range(5)]
    print("Allocate 5")
    print("  handles: %s" % " ".join(str(h) for h in handles))
    line(pool, "after 5 allocations")
    print()

    print("Free handles 1 and 3")
    pool.free(1)
    pool.free(3)
    line(pool, "after 2 frees")
    print("  in_use(1) = %s" % pool.in_use(1))
    print()

    reused = [pool.alloc() for _ in range(3)]
    print("Allocate 3 more")
    print("  handles: %s" % " ".join(str(h) for h in reused))
    line(pool, "after 3 more allocations")
    print()

    print("Allocate until the pool is empty")
    last = []
    while True:
        try:
            last.append(pool.alloc())
        except PoolExhausted as error:
            print("  got handles %s" % " ".join(str(h) for h in last))
            print("  then: %s" % error)
            break
    print()

    print("Stats")
    for key, value in pool.stats().items():
        print("  %-18s %d" % (key, value))
    print()
    print("  the high water mark is the number that matters for sizing: the pool")
    print(
        "  reached %d of %d blocks, so a smaller pool would have failed."
        % (pool.high_water_blocks, pool.block_count)
    )


if __name__ == "__main__":
    main()
