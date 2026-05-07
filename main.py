import argparse
import sys
import ipaddress
from scanner import scan, scan_udp, COMMON_UDP_SERVICES
from output import print_table, save_json

def parse_ports(ports_str: str) -> list[int]:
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

def parse_targets(target_str: str) -> list[str]:
    """Supporta singolo IP, hostname, o range CIDR (es. 192.168.1.0/24)."""
    try:
        network = ipaddress.ip_network(target_str, strict=False)
        return [str(ip) for ip in network.hosts()]
    except ValueError:
        return [target_str]

def main():
    parser = argparse.ArgumentParser(
        description="Port Scanner — 3mme",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  python main.py example.com
  python main.py 192.168.1.1 -p 1-1024
  python main.py 192.168.1.0/24 -p top100 --no-banner
  python main.py 10.0.0.0/24 -p 22,80,443 --output scan.json
  python main.py 8.8.8.8 --udp -p 53 -t 2.0
  python main.py scanme.nmap.org --udp -t 2.0
        """
    )
    parser.add_argument("target", help="Host, IP o range CIDR (es. 192.168.1.0/24)")
    parser.add_argument("-p", "--ports", default="top100")
    parser.add_argument("-t", "--timeout", type=float, default=1.0)
    parser.add_argument("--threads", type=int, default=100)
    parser.add_argument("--no-banner", action="store_true")
    parser.add_argument("--show-closed", action="store_true")
    parser.add_argument("--output", metavar="FILE")
    parser.add_argument("--udp", action="store_true",
                        help="Modalità UDP invece di TCP")

    args = parser.parse_args()

    # Determina le porte
    if args.udp and args.ports == "top100":
        ports = list(COMMON_UDP_SERVICES.keys())
    else:
        try:
            ports = parse_ports(args.ports)
        except ValueError as e:
            print(f"[!] Errore nelle porte: {e}")
            sys.exit(1)

    targets = parse_targets(args.target)
    is_network_scan = len(targets) > 1
    proto = "UDP" if args.udp else "TCP"

    if is_network_scan:
        print(f"[*] Network scan {proto}: {len(targets)} host, {len(ports)} porte ciascuno")
        print(f"[*] Stima: fino a {len(targets) * len(ports)} connessioni totali\n")

    all_results = []

    for i, target in enumerate(targets, 1):
        if is_network_scan:
            print(f"[{i}/{len(targets)}] Scansione {target}...", end=" ", flush=True)
        else:
            print(f"[*] Scansione {proto} di {target} su {len(ports)} porte...")

        try:
            if args.udp:
                result = scan_udp(
                    target=target,
                    ports=ports,
                    timeout=args.timeout if args.timeout != 1.0 else 2.0,
                    threads=args.threads,
                )
            else:
                result = scan(
                    target=target,
                    ports=ports,
                    timeout=args.timeout,
                    threads=args.threads,
                    grab_banners=not args.no_banner,
                )

            if is_network_scan:
                open_count = len(result["open"])
                if open_count > 0:
                    print(f"{open_count} porte aperte")
                    print_table(result, show_closed=False)
                else:
                    print("nessuna porta aperta")
            else:
                print_table(result, show_closed=args.show_closed)

            all_results.append(result)

        except ValueError as e:
            if is_network_scan:
                print(f"errore ({e})")
            else:
                print(f"[!] {e}")

    if args.output and all_results:
        save_network_json(all_results, args.output)

def save_network_json(all_results: list, filepath: str) -> None:
    """Salva i risultati di più host in un unico JSON."""
    import json
    from datetime import datetime, timezone
    from dataclasses import asdict

    output = {
        "meta": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_hosts": len(all_results),
            "hosts_with_open_ports": sum(1 for r in all_results if r["open"]),
        },
        "hosts": [
            {
                "target": r["target"],
                "ip": r["ip"],
                "open_ports": [asdict(p) for p in r["open"]],
            }
            for r in all_results if r["open"]
        ]
    }

    with open(filepath, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n[+] Report salvato in: {filepath}")

if __name__ == "__main__":
    main()