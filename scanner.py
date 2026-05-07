import socket
import concurrent.futures
import errno
from dataclasses import dataclass

@dataclass
class ScanResult:
    port: int
    state: str        # "open" | "closed" | "filtered"
    service: str
    banner: str

COMMON_SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
    443: "HTTPS", 445: "SMB", 3306: "MySQL", 5432: "PostgreSQL",
    6379: "Redis", 8080: "HTTP-alt", 8443: "HTTPS-alt",
}

COMMON_UDP_SERVICES = {
    53: "DNS",
    67: "DHCP",
    68: "DHCP",
    69: "TFTP",
    123: "NTP",
    137: "NetBIOS",
    138: "NetBIOS",
    161: "SNMP",
    162: "SNMP-trap",
    500: "IKE",
    514: "Syslog",
    520: "RIP",
    1194: "OpenVPN",
    1900: "SSDP",
    4500: "IPSec",
    5353: "mDNS",
}

UDP_PROBES = {
    53:  b"\x00\x00\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00"
         b"\x07version\x04bind\x00\x00\x10\x00\x03",  # DNS version
    123: b"\x1b" + b"\x00" * 47,  # NTP
    161: b"\x30\x26\x02\x01\x00\x04\x06public\xa0\x19"
         b"\x02\x01\x00\x02\x01\x00\x02\x01\x00\x30\x0e"
         b"\x30\x0c\x06\x08\x2b\x06\x01\x02\x01\x01\x01\x00\x05\x00",  # SNMP
    1900: b"M-SEARCH * HTTP/1.1\r\nHOST:239.255.255.250:1900\r\n"
          b"ST:ssdp:all\r\nMAN:\"ssdp:discover\"\r\nMX:1\r\n\r\n",  # SSDP
}

def scan_udp_port(ip: str, port: int, timeout: float) -> ScanResult:
    service = COMMON_UDP_SERVICES.get(port, "unknown")
    probe = UDP_PROBES.get(port, b"\x00")  # probe generica se non specifica

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(timeout)
            s.sendto(probe, (ip, port))
            try:
                data, _ = s.recvfrom(1024)
                banner = data.decode("utf-8", errors="ignore").strip()
                return ScanResult(port, "open", service, banner)
            except socket.timeout:
                # Nessuna risposta = open|filtered (ambiguo per UDP)
                return ScanResult(port, "open|filtered", service, "")
    except OSError as e:
        if e.errno in (errno.ECONNREFUSED, errno.EHOSTUNREACH, 10054):
            # ICMP port unreachable — porta chiusa
            return ScanResult(port, "closed", service, "")
        return ScanResult(port, "error", service, "")

def scan_udp(target: str, ports: list[int], timeout: float = 2.0,
             threads: int = 50) -> dict:
    ip = resolve_host(target)
    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {
            executor.submit(scan_udp_port, ip, p, timeout): p
            for p in ports
        }
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda r: r.port)
    return {
        "target": target,
        "ip": ip,
        "total_ports": len(ports),
        "open": [r for r in results if r.state in ("open", "open|filtered")],
        "all": results,
    }

def resolve_host(target: str) -> str:
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        raise ValueError(f"Impossibile risolvere '{target}'")

def grab_banner(ip: str, port: int, timeout: float) -> str:
    try:
        with socket.create_connection((ip, port), timeout=timeout) as s:
            s.settimeout(timeout)
            try:
                # Prima prova a leggere il banner passivo (SSH, FTP, SMTP lo mandano da soli)
                data = s.recv(1024).decode("utf-8", errors="ignore").strip()
                if data:
                    return data
            except socket.timeout:
                pass
            # Se non ha mandato nulla, prova una probe HTTP
            try:
                s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
                return s.recv(1024).decode("utf-8", errors="ignore").strip()
            except Exception:
                return ""
    except Exception:
        return ""

def scan_port(ip: str, port: int, timeout: float, grab: bool) -> ScanResult:
    service = COMMON_SERVICES.get(port, "unknown")
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            banner = grab_banner(ip, port, timeout) if grab else ""
            return ScanResult(port, "open", service, banner)
    except ConnectionRefusedError:
        return ScanResult(port, "closed", service, "")
    except socket.timeout:
        return ScanResult(port, "filtered", service, "")
    except Exception:
        return ScanResult(port, "filtered", service, "")

def scan(target: str, ports: list[int], timeout: float = 1.0,
         threads: int = 100, grab_banners: bool = True) -> dict:
    ip = resolve_host(target)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {
            executor.submit(scan_port, ip, p, timeout, grab_banners): p
            for p in ports
        }
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda r: r.port)
    return {
        "target": target,
        "ip": ip,
        "total_ports": len(ports),
        "open": [r for r in results if r.state == "open"],
        "all": results,
    }