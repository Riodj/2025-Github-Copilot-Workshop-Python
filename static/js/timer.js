class PomodoroTimer {
    constructor() {
        this.timeDisplay = document.getElementById('time');
        this.startBtn = document.getElementById('start-btn');
        this.resetBtn = document.getElementById('reset-btn');
        this.isRunning = false;
        this.totalDuration = 25 * 60;
        this.bindEvents();
        this.updateDisplay();
        this.startAutoUpdate();
    }

    async updateDisplay() {
        const response = await fetch('/api/timer/status');
        const data = await response.json();
        this.displayTime(data.remaining_time);
        this.isRunning = data.is_running;
        this.updateButtonStates();
        // 統計表示
        if (typeof data.completed_sessions !== 'undefined') {
            document.getElementById('completed-sessions').textContent = data.completed_sessions;
            document.getElementById('total-minutes').textContent = (data.completed_sessions * 25) + '分';
        }
        if (data.remaining_time === 0 && data.is_running) {
            await fetch('/api/timer/complete', {method: 'POST'});
            this.updateDisplay();
        }
    }

    startAutoUpdate() {
        setInterval(() => this.updateDisplay(), 1000);
    }

    displayTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        this.timeDisplay.textContent = 
            `${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    }

    updateButtonStates() {
        this.startBtn.disabled = this.isRunning;
    }

    bindEvents() {
        this.startBtn.addEventListener('click', async () => {
            await fetch('/api/timer/start', {method: 'POST'});
            this.updateDisplay();
        });
        this.resetBtn.addEventListener('click', async () => {
            await fetch('/api/timer/reset', {method: 'POST'});
            this.updateDisplay();
        });
    }
}

new PomodoroTimer();
