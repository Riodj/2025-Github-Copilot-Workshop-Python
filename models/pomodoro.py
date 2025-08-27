from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class PomodoroSession:
    id: Optional[str] = None
    duration: int = 25 * 60  # デフォルト25分
    remaining_time: int = 25 * 60
    is_running: bool = False
    is_work_session: bool = True
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    is_completed: bool = False
