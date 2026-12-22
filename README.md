# memory-pool-allocator

A fixed-block memory pool with usage and high-water statistics, in pure Python.

A pool of equal-size blocks cannot fragment: every free block is the same size, so
a request either fits or it does not. That is a good trade for firmware with a
known set of buffers, and a bad one for general allocation, which is why this is a
pool and not an allocator.

What the package actually provides is the accounting: how many blocks are in use,
how high the water mark ever got, and what happens at exhaustion. Those are the
numbers that decide whether the pool is sized right.

No dependencies, Python 3.8+.

## What is in the box

| Module | Purpose |
| --- | --- |
| `pool_alloc/pool.py` | `FixedPool`, `PoolError`, `PoolExhausted` |

## Quick start

```python
from pool_alloc import FixedPool, PoolExhausted

pool = FixedPool(block_size=128, block_count=8)
print(pool.capacity_bytes)        # 1024

a = pool.alloc()                  # 0
b = pool.alloc()                  # 1
pool.free(a)
print(pool.in_use(a))             # False
print(pool.alloc())               # 0, the block is reused
print(pool.stats()["high_water_blocks"])   # 2
```

## What it guarantees, and what it does not

- **No fragmentation.** Every block is the same size, so a freed block is always
  usable for the next request.
- **Exhaustion is an error, not a crash.** `alloc` raises `PoolExhausted`, which a
  firmware wrapper can turn into a dropped packet instead of a reset.
- **Double free is caught.** Freeing a block twice raises, and so does freeing a
  handle that was never allocated or that is outside the pool.
- **Handles are block indices.** A handle that has been freed can be handed out
  again, so a stale handle may point at somebody else's block. Keeping a freed
  handle and using it later is the caller's bug; the pool does not hide it. If you
  need that caught, pair the handle with a generation counter in your own code.
- **No memory.** The pool does not own bytes. It tracks which blocks are in use,
  so the size accounting is a model of a real pool, not a buffer you can write to.

## Example output

`python examples/demo.py`:

```
Pool: 8 blocks x 128 bytes = 1024 bytes

Allocate 5
  handles: 0 1 2 3 4
  after 5 allocations                used 5 blocks (640 bytes), free 3

Free handles 1 and 3
  after 2 frees                      used 3 blocks (384 bytes), free 5
  in_use(1) = False

Allocate 3 more
  handles: 1 3 5
  after 3 more allocations           used 6 blocks (768 bytes), free 2

Allocate until the pool is empty
  got handles 6 7
  then: no free block in a pool of 8 x 128 bytes

Stats
  block_size         128
  block_count        8
  capacity_bytes     1024
  used_blocks        8
  free_blocks        0
  used_bytes         1024
  high_water_blocks  8
  high_water_bytes   1024
  allocations        10
  frees              2

  the high water mark is the number that matters for sizing: the pool
  reached 8 of 8 blocks, so a smaller pool would have failed.
```

The sizes are made up for the example. The run is deterministic: no clock, no
randomness.

## Tests

```
python -m pytest -q
```

The suite covers capacity, handle order, exhaustion with its message, block reuse
after free, double free, out-of-range handles, the high-water mark surviving a
drop in usage, `reset` keeping the high water, the full stats dictionary, the
constructor validation and the repr.

## Notes and limits

- One block size. A pool that serves 16-byte and 400-byte requests needs two pools
  or a block size that wastes the difference.
- No alignment, no headers, no bounds. Real pool implementations carry a header or
  rely on alignment; this one only tracks occupancy.
- First-fit search from block zero, so the low blocks are used first. That is fine
  for a few dozen blocks and would be the wrong structure for thousands.
- Nothing here has been run on hardware, and no claims are made about the
  behaviour of any particular heap or RTOS allocator.

## Layout

```
pool_alloc/          package
tests/               pytest suite
examples/demo.py     the run above
```
