import datetime


class Clock:
    def __init__(self):
        self.now = datetime.datetime.now()

    def advance(self, minutes):
        self.now += datetime.timedelta(minutes=minutes)

    def get_current_time(self):
        return self.now

    def set_time(self, dt: datetime.datetime):
        self.now = dt


clock = Clock()
