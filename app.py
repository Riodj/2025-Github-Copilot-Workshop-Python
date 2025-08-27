# app.py - 最小構成


from flask import Flask, render_template, jsonify, request
from services.timer_service import TimerService


app = Flask(__name__)
timer_service = TimerService()


@app.route('/')
def index():
	return render_template('index.html')


@app.route('/api/timer/status')
def get_status():
	return jsonify(timer_service.get_current_status())



@app.route('/api/timer/start', methods=['POST'])
def start_timer():
	timer_service.start_timer()
	return jsonify({'status': 'started'})

@app.route('/api/timer/pause', methods=['POST'])
def pause_timer():
	timer_service.pause_timer()
	return jsonify({'status': 'paused'})

@app.route('/api/timer/reset', methods=['POST'])
def reset_timer():
	timer_service.reset_timer()
	return jsonify({'status': 'reset'})

@app.route('/api/timer/complete', methods=['POST'])
def complete_timer():
	timer_service.complete_session()
	return jsonify({'status': 'completed'})

if __name__ == '__main__':
	app.run(debug=True)
