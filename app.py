import logging
import random
import time
from flask import Flask
import json
from datetime import datetime
import os
import threading
import schedule

app = Flask(__name__)

# Create logs directory if it doesn't exist
os.makedirs('/app/logs', exist_ok=True)

# Only disable werkzeug's access logs, not error logs
logging.getLogger('werkzeug').setLevel(logging.ERROR)

# Custom JSON formatter
class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "service": "flask-app"
        }
        return json.dumps(log_data)

# Configure our application logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Remove any existing handlers
logger.handlers = []

# File handler with JSON formatting
file_handler = logging.FileHandler('/app/logs/app.log')
file_handler.setFormatter(JSONFormatter())
logger.addHandler(file_handler)

# Console handler for debugging
console_handler = logging.StreamHandler()
console_handler.setFormatter(logging.Formatter('%(levelname)s - %(message)s'))
logger.addHandler(console_handler)

# Function to generate fake logs
def generate_fake_logs():
    log_levels = ['INFO', 'WARNING', 'ERROR', 'DEBUG']
    messages = [
        'User login successful',
        'Database connection established',
        'Cache miss occurred',
        'Payment processed',
        'API request received',
        'File uploaded successfully',
        'Authentication failed',
        'Resource not found',
        'Cache hit - performance improved',
        'Database query executed',
        'Session created for user',
        'Email notification sent',
        'File download completed',
        'API rate limit approaching',
        'Security scan completed',
        'Backup process started'
    ]
    
    endpoints = ['/api/users', '/api/products', '/api/orders', '/auth/login', '/health', '/metrics']
    users = ['user123', 'admin', 'guest', 'john_doe', 'jane_smith', 'service_account']
    
    # Generate 3-8 random log entries
    num_entries = random.randint(3, 8)
    
    for i in range(num_entries):
        level = random.choice(log_levels)
        message = random.choice(messages)
        endpoint = random.choice(endpoints)
        user = random.choice(users)
        response_time = random.randint(50, 1500)
        
        # Create structured log entry
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message,
            "service": "flask-app",
            "endpoint": endpoint,
            "user": user,
            "response_time_ms": response_time,
            "request_id": f"req_{random.randint(1000, 9999)}",
            "session_id": f"sess_{random.randint(10000, 99999)}"
        }
        
        if level == 'INFO':
            logger.info(json.dumps(log_entry))
        elif level == 'WARNING':
            logger.warning(json.dumps(log_entry))
        elif level == 'ERROR':
            logger.error(json.dumps(log_entry))
        elif level == 'DEBUG':
            logger.debug(json.dumps(log_entry))
    
    logger.info(json.dumps({
        "timestamp": datetime.now().isoformat(),
        "level": "INFO",
        "message": f"Auto-generated {num_entries} log entries",
        "service": "log-generator",
        "type": "batch_complete"
    }))

# Background scheduler function
def run_scheduler():
    def job():
        generate_fake_logs()
    
    # Schedule the job to run every 30 seconds
    schedule.every(30).seconds.do(job)
    
    # Run immediately once
    job()
    
    # Keep the scheduler running
    while True:
        schedule.run_pending()
        time.sleep(1)

# Start the background scheduler
def start_scheduler():
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    logger.info(json.dumps({
        "timestamp": datetime.now().isoformat(),
        "level": "INFO", 
        "message": "Auto-log generator started (30 second interval)",
        "service": "scheduler"
    }))

@app.route('/')
def hello():
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": "INFO",
        "message": "Hello endpoint accessed",
        "service": "flask-app",
        "endpoint": "/",
        "user": "anonymous",
        "response_time_ms": random.randint(50, 200)
    }
    logger.info(json.dumps(log_entry))
    return 'Hello World!'

@app.route('/health')
def health():
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": "INFO",
        "message": "Health check endpoint accessed",
        "service": "flask-app", 
        "endpoint": "/health",
        "response_time_ms": random.randint(20, 100)
    }
    logger.info(json.dumps(log_entry))
    return {'status': 'healthy', 'timestamp': datetime.now().isoformat()}

@app.route('/generate-logs')
def generate_logs_manual():
    generate_fake_logs()
    return {'generated': 'batch completed', 'status': 'logs created', 'timestamp': datetime.now().isoformat()}

@app.route('/logs/status')
def logs_status():
    try:
        with open('/app/logs/app.log', 'r') as f:
            lines = f.readlines()
            last_line = lines[-1] if lines else "No logs yet"
        return {
            'log_file_exists': True,
            'total_lines': len(lines),
            'last_entry': last_line.strip(),
            'file_size': os.path.getsize('/app/logs/app.log') if os.path.exists('/app/logs/app.log') else 0
        }
    except Exception as e:
        return {'error': str(e)}

if __name__ == '__main__':
    # Start the automatic log generator
    start_scheduler()
    
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
