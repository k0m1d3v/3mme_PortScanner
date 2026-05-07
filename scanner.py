import socket
import concurrent.futures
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