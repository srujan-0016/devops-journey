import os
from flask import Flask, jsonify
import pg8000.native

app = Flask(__name__)

def get_conn():
    return pg8000.native.Connection(
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.environ.get("POSTGRES_HOST", "db"),
        database=os.environ["POSTGRES_DB"],
    )

@app.route("/")
def home():
    return "Hello from my DevOps project!"

@app.route("/health")
def health():
    return jsonify(status="ok")

@app.route("/visits")
def visits():
    conn = get_conn()
    conn.run("CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY, at TIMESTAMP DEFAULT now())")
    conn.run("INSERT INTO visits DEFAULT VALUES")
    count = conn.run("SELECT COUNT(*) FROM visits")[0][0]
    conn.close()
    return jsonify(visits=count)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
