from models.pomodoro import PomodoroSession
from datetime import datetime

class TimerService:
    def __init__(self):
        self.current_session = None
        self.completed_sessions = 0

    def start_timer(self) -> 'PomodoroSession':
        if not self.current_session:
            self.current_session = PomodoroSession()
        self.current_session.is_running = True
        self.current_session.start_time = datetime.now()
        return self.current_session

    def pause_timer(self):
        if self.current_session and self.current_session.is_running:
            elapsed = (datetime.now() - self.current_session.start_time).total_seconds()
            self.current_session.remaining_time = max(0, self.current_session.duration - int(elapsed))
            self.current_session.is_running = False

    def reset_timer(self):
        if self.current_session:
            self.current_session.remaining_time = self.current_session.duration
            self.current_session.is_running = False
            self.current_session.start_time = None

    def complete_session(self):
        if self.current_session:
            self.current_session.is_completed = True
            self.current_session.end_time = datetime.now()
            self.completed_sessions += 1
            self.current_session = None

    def get_current_status(self) -> dict:
        if not self.current_session:
            return {
                'remaining_time': 25 * 60,
                'is_running': False,
                'is_work_session': True,
                'completed_sessions': self.completed_sessions
            }
        # リアルタイム計算
        if self.current_session.is_running:
            elapsed = (datetime.now() - self.current_session.start_time).total_seconds()
            remaining = max(0, self.current_session.duration - elapsed)
            self.current_session.remaining_time = int(remaining)
        return {
            'remaining_time': self.current_session.remaining_time,
            'is_running': self.current_session.is_running,
            'is_work_session': self.current_session.is_work_session,
            'completed_sessions': self.completed_sessions
        }
