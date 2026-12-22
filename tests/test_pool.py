import pytest

from pool_alloc import FixedPool, PoolError, PoolExhausted


def test_capacity_is_blocks_times_size():
    pool = FixedPool(block_size=128, block_count=8)
    assert pool.capacity_bytes == 1024
    assert pool.free_blocks == 8
    assert pool.used_blocks == 0
    assert pool.used_bytes == 0


def test_allocation_returns_handles_in_order():
    pool = FixedPool(64, 3)
    assert pool.alloc() == 0
    assert pool.alloc() == 1
    assert pool.alloc() == 2
    assert pool.used_blocks == 3
    assert pool.used_bytes == 192


def test_the_pool_runs_out_and_says_so():
    pool = FixedPool(16, 2)
    pool.alloc()
    pool.alloc()
    with pytest.raises(PoolExhausted) as info:
        pool.alloc()
    assert "2 x 16" in str(info.value)


def test_a_freed_block_is_reused():
    pool = FixedPool(32, 2)
    first = pool.alloc()
    second = pool.alloc()
    pool.free(first)
    assert pool.free_blocks == 1
    assert pool.alloc() == first
    assert pool.in_use(first) is True
    assert pool.in_use(second) is True


def test_freeing_twice_is_an_error():
    pool = FixedPool(32, 2)
    handle = pool.alloc()
    pool.free(handle)
    with pytest.raises(PoolError):
        pool.free(handle)


def test_a_handle_outside_the_pool_is_an_error():
    pool = FixedPool(32, 2)
    with pytest.raises(PoolError):
        pool.free(2)
    with pytest.raises(PoolError):
        pool.free(-1)
    with pytest.raises(PoolError):
        pool.in_use(99)


def test_high_water_tracks_the_peak():
    pool = FixedPool(10, 5)
    handles = [pool.alloc() for _ in range(4)]
    assert pool.high_water_blocks == 4
    pool.free(handles[0])
    pool.free(handles[1])
    assert pool.used_blocks == 2
    assert pool.high_water_blocks == 4
    assert pool.high_water_bytes == 40


def test_reset_frees_everything_and_keeps_the_high_water():
    pool = FixedPool(10, 3)
    pool.alloc()
    pool.alloc()
    pool.reset()
    assert pool.used_blocks == 0
    assert pool.free_blocks == 3
    assert pool.high_water_blocks == 2


def test_stats_reports_the_numbers():
    pool = FixedPool(100, 4)
    pool.alloc()
    handle = pool.alloc()
    pool.free(handle)
    stats = pool.stats()
    assert stats["block_size"] == 100
    assert stats["block_count"] == 4
    assert stats["capacity_bytes"] == 400
    assert stats["used_blocks"] == 1
    assert stats["free_blocks"] == 3
    assert stats["used_bytes"] == 100
    assert stats["high_water_blocks"] == 2
    assert stats["high_water_bytes"] == 200
    assert stats["allocations"] == 2
    assert stats["frees"] == 1


def test_constructor_validation():
    with pytest.raises(ValueError):
        FixedPool(0, 4)
    with pytest.raises(ValueError):
        FixedPool(-8, 4)
    with pytest.raises(ValueError):
        FixedPool(16, 0)
    with pytest.raises(ValueError):
        FixedPool(16, -1)


def test_repr_shows_the_shape():
    pool = FixedPool(8, 2)
    pool.alloc()
    assert repr(pool) == "FixedPool(block_size=8, block_count=2, used=1)"
