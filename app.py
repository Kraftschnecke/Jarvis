from flask import Flask, request, jsonify, render_template, Response
import serial
import serial.tools.list_ports
import time
import atexit
import threading
from functools import wraps
import logging
import sqlite3
from datetime import datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
def init_db():
    conn = sqlite3.connect("jarvis.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp INTEGER NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

USERNAME = "moritz"
PASSWORD = "1"  
temperature = None
humidity = None
last_db_save = 0
auto_mode = False

def check_auth(username, password):
    return username == USERNAME and password == PASSWORD

def authenticate():
    return Response(
        'Login required', 401,
        {'WWW-Authenticate': 'Basic realm="Jarvis Login"'}
    )

def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated

# Globale Variablen für Sensorwerte


# Arduino-Verbindung aufbauen
def connect_arduino():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        try:
            arduino = serial.Serial(port.device, 9600, timeout=2)
            time.sleep(2)
            print(f"Arduino verbunden auf {port.device}")
            return arduino
        except Exception as e:
            print(f"Keine Verbindung auf {port.device}: {e}")
    return None

arduino = None

try:
    arduino = connect_arduino()
except Exception as e:
    print("Arduino nicht verfügbar:", e)

# Serielle Verbindung sauber schließen
def close_serial():
    if 'arduino' in globals() and arduino and arduino.is_open:
        arduino.close()
        print("Serial-Port geschlossen")

atexit.register(close_serial)

def read_sensor_loop():
    global temperature, humidity, last_db_save

    if not arduino:
        print("Kein Arduino verbunden. Sensorlesung gestoppt.")
        return

    while True:
        try:
            if arduino.in_waiting:
                line = arduino.readline().decode("utf-8").strip()

                if "TEMP:" in line and "HUM:" in line:
                    try:
                        parts = line.replace("TEMP:", "").replace("HUM:", "").split(";")
                        temperature = float(parts[0].strip())
                        humidity = float(parts[1].strip())

                        logging.debug(
                            f"Gelesen: Temp={temperature}°C, Feuchte={humidity}%"
                        )

                        # --- Alle 5 Minuten in DB speichern ---
                        current_time = time.time()

                        if current_time - last_db_save >= 180:
                            conn = sqlite3.connect("jarvis.db")
                            cursor = conn.cursor()

                            cursor.execute(
                                "INSERT INTO sensor_data (timestamp, temperature, humidity) VALUES (?, ?, ?)",
                                (int(time.time()), temperature, humidity),
                            )

                            conn.commit()
                            conn.close()

                            last_db_save = current_time
                            logging.info("Sensorwert in Datenbank gespeichert.")

                    except ValueError:
                        logging.warning(f"Fehler beim Parsen: {line}")

        except Exception as e:
            logging.error(f"Fehler beim Lesen der seriellen Daten: {e}")

        time.sleep(1)

# Sensor-Thread starten
sensor_thread = threading.Thread(target=read_sensor_loop, daemon=True)
sensor_thread.start()

@app.route("/")
@requires_auth
def home():
    return render_template("index.html", temp=temperature, hum=humidity)

@app.route("/api/command", methods=["POST"])
@requires_auth
def handle_command():
    global auto_mode

    if not arduino:
        return jsonify({"error": "Arduino nicht verbunden"}), 500

    command = request.form.get("command", "").lower()

    if "licht an" in command:
        arduino.write(b"on\n")
        return jsonify({"message": "Licht an!"})
    elif "licht aus" in command:
        arduino.write(b"off\n")
        return jsonify({"message": "Licht aus!"})
    elif "blink" in command:
        arduino.write(b"blink\n")
        time.sleep(1)
        return jsonify({"message": "LED blinkt!"})
    elif "automode_on" in command:
        arduino.write(b"automode_on\n")
        auto_mode = True
        return jsonify({"message": "Auto-Modus aktiviert", "auto_mode": True})

    elif "automode_off" in command:
        arduino.write(b"automode_off\n")
        auto_mode = False
        return jsonify({"message": "Auto-Modus deaktiviert", "auto_mode": False})
    else:
        return jsonify({"error": "Unbekannter Befehl"}), 400
    
@app.route("/api/history")
@requires_auth
def get_history():
    start = request.args.get("start")
    end = request.args.get("end")

    conn = sqlite3.connect("jarvis.db")
    cursor = conn.cursor()

    if start and end:
        cursor.execute("""
            SELECT timestamp, temperature, humidity
            FROM sensor_data
            WHERE timestamp BETWEEN ? AND ?
            ORDER BY timestamp ASC
        """, (int(start), int(end)))
    else:
        now = int(time.time())
        one_day_ago = now - 86400

        cursor.execute("""
            SELECT timestamp, temperature, humidity
            FROM sensor_data
            WHERE timestamp >= ?
            ORDER BY timestamp ASC
        """, (one_day_ago,))

    rows = cursor.fetchall()
    conn.close()

    data = [
        {
            "timestamp": row[0],
            "temperature": row[1],
            "humidity": row[2],
        }
        for row in rows
    ]

    return jsonify(data)

@app.route("/api/status")
def get_get_status():
    return jsonify({
        "auto_mode": auto_mode
    })
def heartbeat_loop():
    while True:
        if arduino:
            try:
                arduino.write(b"#alive\n")
            except:
                pass
        time.sleep(10)

heartbeat_thread = threading.Thread(target=heartbeat_loop, daemon=True)
heartbeat_thread.start()

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)