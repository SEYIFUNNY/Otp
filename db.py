# db.py
import sqlite3
import datetime
import os
import threading

_DB_FILE = os.path.join(os.path.dirname(__file__), 'bot.db')
_DB_LOCK = threading.Lock()

def init_db():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS otps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT,
                otp TEXT,
                full_msg TEXT,
                service TEXT,
                country TEXT,
                timestamp TEXT,
                forwarded INTEGER DEFAULT 0,
                UNIQUE(number, otp)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS status (
                id INTEGER PRIMARY KEY,
                status TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS errors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                error_msg TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS panels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT,
                panel_name TEXT,
                UNIQUE(service, panel_name)
            )
        ''')
        conn.commit()
        conn.close()

def save_otp(number, otp, full_msg, service, country):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        timestamp = datetime.datetime.now(datetime.UTC).isoformat()
        try:
            cursor.execute('''
                INSERT INTO otps (number, otp, full_msg, service, country, timestamp) VALUES (?, ?, ?, ?, ?, ?)
            ''', (number, otp, full_msg, service, country, timestamp))
            conn.commit()
        except sqlite3.IntegrityError:
            print(f"Duplicate OTP found for number {number}. Skipping.")
        conn.close()

def get_unforwarded_otps():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT number, otp, full_msg, service, country, timestamp FROM otps WHERE forwarded = 0')
        rows = cursor.fetchall()
        conn.close()
        return [{"number": r[0], "otp": r[1], "full_msg": r[2], "service": r[3], "country": r[4], "fetched_at": r[5]} for r in rows]

def mark_otp_as_forwarded(number, otp):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('UPDATE otps SET forwarded = 1 WHERE number = ? AND otp = ?', (number, otp))
        conn.commit()
        conn.close()

def otp_exists(number, otp):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM otps WHERE number = ? AND otp = ?', (number, otp))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

def count_otps():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM otps')
        count = cursor.fetchone()[0]
        conn.close()
        return count

def clear_otps():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM otps')
        conn.commit()
        conn.close()

def set_status(status):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('INSERT OR REPLACE INTO status (id, status) VALUES (?, ?)', (1, status))
        conn.commit()
        conn.close()

def get_status():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT status FROM status WHERE id = 1')
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else "unknown"

def save_error(error_msg):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        timestamp = datetime.datetime.now(datetime.UTC).isoformat()
        cursor.execute('INSERT INTO errors (timestamp, error_msg) VALUES (?, ?)', (timestamp, error_msg))
        conn.commit()
        conn.close()

def get_errors(limit=10):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT error_msg, timestamp FROM errors ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows
        
def clear_panels():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM panels')
        conn.commit()
        conn.close()

def save_panel(service, panel_name):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO panels (service, panel_name) VALUES (?, ?)', (service, panel_name))
            conn.commit()
        except sqlite3.IntegrityError:
            # Panel already exists, no action needed
            pass
        conn.close()

def panel_exists(service, panel_name):
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT 1 FROM panels WHERE service = ? AND panel_name = ?', (service, panel_name))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

def clear_all():
    with _DB_LOCK:
        conn = sqlite3.connect(_DB_FILE)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM otps')
        cursor.execute('DELETE FROM status')
        cursor.execute('DELETE FROM errors')
        cursor.execute('DELETE FROM panels')
        conn.commit()
        conn.close()

