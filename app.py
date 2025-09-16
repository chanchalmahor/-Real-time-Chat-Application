from flask import Flask, render_template, request
from flask_socketio import SocketIO, send
import sqlite3, time

app = Flask(__name__)
app.config["SECRET_KEY"] = "secret!"
socketio = SocketIO(app)

# --- Initialize Database ---
def init_db():
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    message TEXT,
                    timestamp TEXT
                )""")
    conn.commit()
    conn.close()

init_db()

# --- Routes ---
@app.route("/")
def index():
    return render_template("chat.html")

# --- WebSocket Events ---
@socketio.on("message")
def handle_message(data):
    username = data.get("username", "Anonymous")
    msg = data.get("message", "")
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    # Save to DB
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute("INSERT INTO messages (username, message, timestamp) VALUES (?,?,?)",
              (username, msg, timestamp))
    conn.commit()
    conn.close()

    # Broadcast message to all
    send({"username": username, "message": msg, "timestamp": timestamp}, broadcast=True)

if __name__ == "__main__":
    socketio.run(app, debug=True)
