import queue
import threading


class ScraperState:
    def __init__(self):
        self.books = []
        self.is_running = False
        self.progress = 0
        self.total = 0
        self.current_category = ""
        self.books_found = 0
        self.error = None
        self.completed = False
        self.lock = threading.Lock()          # protects book data & flags
        self._eq_lock = threading.Lock()      # dedicated lock for event_queues
        self.event_queues = []

    def reset(self):
        with self.lock:
            self.books = []
            self.is_running = True
            self.progress = 0
            self.total = 0
            self.current_category = ""
            self.books_found = 0
            self.error = None
            self.completed = False
        # Clear queues under their own lock
        with self._eq_lock:
            self.event_queues = []

    def push_event(self, event: dict):
        """Broadcast event to all SSE subscribers (thread-safe)."""
        with self._eq_lock:
            queues = list(self.event_queues)   # snapshot to avoid mutation issues
        dead = []
        for q in queues:
            try:
                q.put_nowait(event)
            except queue.Full:
                dead.append(q)
        if dead:
            with self._eq_lock:
                for q in dead:
                    if q in self.event_queues:
                        self.event_queues.remove(q)

    def subscribe(self):
        q = queue.Queue(maxsize=200)
        with self._eq_lock:
            self.event_queues.append(q)
        return q

    def unsubscribe(self, q):
        with self._eq_lock:
            if q in self.event_queues:
                self.event_queues.remove(q)


state = ScraperState()
