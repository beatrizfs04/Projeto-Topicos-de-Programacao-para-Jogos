import collections

class Event:
    pass

class ScoreUpdatedEvent(Event):
    def __init__(self, score):
        self.score = score

class HealthChangedEvent(Event):
    def __init__(self, health):
        self.health = health

class GamePausedEvent(Event):
    def __init__(self, is_paused):
        self.is_paused = is_paused

class PlayerShootsEvent(Event):
    def __init__(self, pos, direction):
        self.pos = pos             
        self.direction = direction 

class EnemyDiedEvent(Event):
    def __init__(self, pos):
        self.pos = pos

class KeyCollectedEvent(Event):
    def __init__(self, total_keys):
        self.total_keys = total_keys

class GameOverEvent(Event):
    def __init__(self, is_game_over):
        self.is_game_over = is_game_over

class EventQueue:
    _instance = None

    @staticmethod
    def get_instance():
        if EventQueue._instance is None:
            EventQueue._instance = EventQueue()
        return EventQueue._instance

    def __init__(self):
        if EventQueue._instance is not None:
            raise Exception("Singleton!")
        
        self.event_queue = collections.deque()
        self.listeners = {}

    def add_listener(self, event_type, listener):
        if event_type not in self.listeners:
            self.listeners[event_type] = []
        if listener not in self.listeners[event_type]:
            self.listeners[event_type].append(listener)

    def remove_listener(self, event_type, listener):
        if event_type in self.listeners:
            if listener in self.listeners[event_type]:
                self.listeners[event_type].remove(listener)

    def post(self, event):
        self.event_queue.append(event)

    def process(self):
        while self.event_queue:
            event = self.event_queue.popleft()
            event_type = type(event)

            if event_type in self.listeners:
                for listener in self.listeners[event_type][:]:
                    listener(event)