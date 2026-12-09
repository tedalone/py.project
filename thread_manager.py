"""Small background worker for I/O-style tasks, with safe result delivery."""
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

class ThreadManager:
    def __init__(self, workers=2):
        self._executor = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="bank-worker")
        self._lock = Lock()
        self._closed = False

    def submit(self, function, *args, **kwargs):
        with self._lock:
            if self._closed:
                raise RuntimeError("Thread manager has been shut down.")
            return self._executor.submit(function, *args, **kwargs)

    def shutdown(self):
        with self._lock:
            if not self._closed:
                self._closed = True
                self._executor.shutdown(wait=True, cancel_futures=False)
