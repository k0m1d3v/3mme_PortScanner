from flask import Flask, request, jsonify
from flask_cors import CORS
from scanner import scan
import threading

app = Flask(__name__)
CORS(app)

# Dizionario per tenere traccia delle scansioni in corso
scans = {}

@app.route("/api/scan", methods=["POST"])
def start_scan():
    print("Ricevuta richiesta:", request.json)
    data = request.json
    target = data.get("target")
    ports_str = data.get("ports", "top100")
    timeout = float(data.get("timeout", 1.0))
    threads = int(data.get("threads", 100))
    grab_banners = data.get("banners", True)

    if not target:
        return jsonify({"error": "target richiesto"}), 400

    try:
        ports = parse_ports(ports_str)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    scan_id = f"{target}_{len(scans)}"
    scans[scan_id] = {"status": "running", "result": None}

    def run():
        try:
            result = scan(target, ports, timeout, threads, grab_banners)
            scans[scan_id]["result"] = {
                "target": result["target"],
                "ip": result["ip"],
                "total_ports": result["total_ports"],
                "open_ports": [
                    {
                        "port": r.port,
                        "state": r.state,
                        "service": r.service,
                        "banner": r.banner,
                    }
                    for r in result["open"]
                ],
            }
            scans[scan_id]["status"] = "done"
        except Exception as e:
            scans[scan_id]["status"] = "error"
            scans[scan_id]["error"] = str(e)

    threading.Thread(target=run, daemon=True).start()
    return jsonify({"scan_id": scan_id}), 202

@app.route("/api/scan/<scan_id>", methods=["GET"])
def get_scan(scan_id):
    if scan_id not in scans:
        return jsonify({"error": "scan non trovata"}), 404
    return jsonify(scans[scan_id])

def parse_ports(ports_str):
    TOP_100 = [21,22,23,25,53,80,110,135,139,143,194,443,445,
               993,995,1723,3306,3389,5432,5900,6379,8080,8443,8888]
    if ports_str == "top100":
        return TOP_100
    ports = set()
    for part in ports_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-")
            ports.update(range(int(start), int(end) + 1))
        else:
            ports.add(int(part))
    return sorted(ports)

@app.errorhandler(Exception)
def handle_error(e):
    return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)