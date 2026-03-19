"""
Thread pool for background tasks in MiroFish backend.
Replaces ad-hoc daemon thread spawning with a bounded, gracefully-shutdown pool.
"""

from concurrent.futures import ThreadPoolExecutor
import atexit

# Global thread pool with bounded size
_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="mirofish")


def submit_background_task(fn, *args, **kwargs):
    """Submit a function to run in the background thread pool."""
    return _executor.submit(fn, *args, **kwargs)


def shutdown_pool():
    """Gracefully shut down the thread pool."""
    _executor.shutdown(wait=True, cancel_futures=False)


atexit.register(shutdown_pool)
