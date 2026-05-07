import json
from datetime import datetime
from dataclasses import asdict

def print_table(scan_data: dict, show_closed: bool = False) -> None:
    open_ports = scan_data["open"]
    target = scan_data["target"]
    ip = scan_data["ip"]

    print(f"\n{'='*60}")
    print(f"  Target : {target} ({ip})")
    print(f"  Porte  : {scan_data['total_ports']} scansionate")
    print(f"  Aperte : {len(open_ports)}")
    print(f"{'='*60}")

    if not open_ports:
        print("  Nessuna porta aperta trovata.\n")
        return

    print(f"  {'PORTA':<8} {'STATO':<10} {'SERVIZIO':<12} BANNER")
    print(f"  {'-'*56}")
    ports_to_show = scan_data["all"] if show_closed else open_ports
    for r in ports_to_show:
        banner_preview = r.banner[:40].replace("\n", " ") if r.banner else ""
        print(f"  {r.port:<8} {r.state:<10} {r.service:<12} {banner_preview}")
    print()

def save_json(scan_data: dict, filepath: str) -> None:
    output = {
        "meta": {
            "target": scan_data["target"],
            "ip": scan_data["ip"],
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "total_ports": scan_data["total_ports"],
        },
        "open_ports": [asdict(r) for r in scan_data["open"]],
    }
    with open(filepath, "w") as f:
        json.dump(output, f, indent=2)
    print(f"[+] Report salvato in: {filepath}")