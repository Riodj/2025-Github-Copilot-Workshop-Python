
import sys
import os
import pytest
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from services.timer_service import TimerService
from models.pomodoro import PomodoroSession
import time
from datetime import datetime, timedelta

def test_initial_status():
    service = TimerService()
    status = service.get_current_status()
    assert status['is_running'] is False
    assert status['remaining_time'] == 25 * 60
    assert status['completed_sessions'] == 0
    assert status['is_work_session'] is True

def test_start_timer():
    service = TimerService()
    session = service.start_timer()
    assert session.is_running is True
    assert session.remaining_time == 25 * 60
    assert session.start_time is not None
    status = service.get_current_status()
    assert status['is_running'] is True

def test_pause_and_reset():
    service = TimerService()
    service.start_timer()
    # simulate 2 seconds elapsed
    service.current_session.start_time -= timedelta(seconds=2)
    service.pause_timer()
    paused_time = service.current_session.remaining_time
    assert paused_time <= 25 * 60 - 2
    assert service.current_session.is_running is False
    service.reset_timer()
    assert service.current_session.remaining_time == 25 * 60
    assert service.current_session.is_running is False

def test_complete_session():
    service = TimerService()
    service.start_timer()
    service.complete_session()
    assert service.completed_sessions == 1
    assert service.current_session is None
    status = service.get_current_status()
    assert status['completed_sessions'] == 1
    assert status['is_running'] is False
