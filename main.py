import argparse
import sys
from scanner import scan
from output import print_table, save_json

def parse_ports(ports_str: str) -> list[int]:
    """Supporta '80,443', '1-1024', 'top100' o combinazioni."""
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

def main():
    parser = argparse.ArgumentParser(
        description="Port Scanner — by Mirko",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  python main.py example.com
  python main.py 192.168.1.1 -p 1-1024
  python main.py scanme.nmap.org -p top100 --output scan.json
  python main.py 10.0.0.1 -p 80,443,8080 -t 0.5 --threads 200
        """
    )
    parser.add_argument("target", help="Host o IP da scansionare")
    parser.add_argument("-p", "--ports", default="top100",
                        help="Porte: '80,443', '1-1024', 'top100' (default)")
    parser.add_argument("-t", "--timeout", type=float, default=1.0,
                        help="Timeout per porta in secondi (default: 1.0)")
    parser.add_argument("--threads", type=int, default=100,
                        help="Thread concorrenti (default: 100)")
    parser.add_argument("--no-banner", action="store_true",
                        help="Disabilita il banner grabbing")
    parser.add_argument("--show-closed", action="store_true",
                        help="Mostra anche le porte chiuse/filtrate")
    parser.add_argument("--output", metavar="FILE",
                        help="Salva i risultati in JSON")

    args = parser.parse_args()

    try:
        ports = parse_ports(args.ports)
    except ValueError as e:
        print(f"[!] Errore nelle porte: {e}")
        sys.exit(1)

    print(f"[*] Scansione di {args.target} su {len(ports)} porte...")

    try:
        result = scan(
            target=args.target,
            ports=ports,
            timeout=args.timeout,
            threads=args.threads,
            grab_banners=not args.no_banner,
        )
    except ValueError as e:
        print(f"[!] {e}")
        sys.exit(1)

    print_table(result, show_closed=args.show_closed)

    if args.output:
        save_json(result, args.output)

if __name__ == "__main__":
    main()