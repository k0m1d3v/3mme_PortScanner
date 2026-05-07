# port-scanner

A fast, multithreaded TCP port scanner written in Python. Supports single hosts, CIDR network ranges, banner grabbing, and JSON output — designed to be extended with a web UI.

---

## Features

- Multithreaded scanning via `ThreadPoolExecutor` (up to 200+ threads)
- CIDR network range scanning (e.g. `192.168.1.0/24`)
- Banner grabbing on open ports (passive + HTTP probe)
- DNS resolution of hostnames
- Flexible port selection: single ports, ranges, comma-separated, or `top100` preset
- Output to terminal (formatted table) and/or JSON file
- Clean CLI built with `argparse`

---

## Requirements

- Python 3.10+
- No external dependencies — only standard library

---

## Installation

```bash
git clone https://github.com/k0m1d3v/port-scanner.git
cd port-scanner
```

No `pip install` needed.

---

## Usage

```bash
python main.py <target> [options]
```

### Arguments

| Argument | Description | Default |
|---|---|---|
| `target` | Hostname, IP, or CIDR range (e.g. `192.168.1.0/24`) | *(required)* |
| `-p`, `--ports` | Port selection (see below) | `top100` |
| `-t`, `--timeout` | Timeout per port in seconds | `1.0` |
| `--threads` | Number of concurrent threads | `100` |
| `--no-banner` | Disable banner grabbing | `False` |
| `--show-closed` | Show closed/filtered ports too | `False` |
| `--output FILE` | Save results to a JSON file | `None` |

### Port selection

| Format | Example | Description |
|---|---|---|
| Preset | `top100` | 24 most common ports |
| Range | `1-1024` | All ports from 1 to 1024 |
| List | `80,443,8080` | Specific ports |
| Mixed | `22,80,8000-8100` | Combination |

---

## Examples

```bash
# Scan top 100 ports on a single host
python main.py scanme.nmap.org

# Scan an entire network range (CIDR)
python main.py 192.168.1.0/24 -p 22,80,443 --no-banner --output network.json

# Full port range scan with JSON output
python main.py 192.168.1.1 -p 1-65535 --output result.json

# Fast network scan, no banner grabbing
python main.py 10.0.0.0/24 -p top100 -t 0.5 --threads 200 --no-banner

# Specific ports, show all results including closed
python main.py example.com -p 22,80,443,3306 --show-closed
```

### Sample output — single host

```
============================================================
  Target : scanme.nmap.org (45.33.32.156)
  Porte  : 24 scansionate
  Aperte : 2
============================================================
  PORTA    STATO      SERVIZIO     BANNER
  --------------------------------------------------------
  22       open       SSH          SSH-2.0-OpenSSH_6.6.1p1
  80       open       HTTP         HTTP/1.1 200 OK
```

### Sample output — network scan

```
[*] Network scan: 254 host, 8 porte ciascuno
[*] Stima: fino a 2032 connessioni totali

[1/254]  Scansione 192.168.1.1...   nessuna porta aperta
[13/254] Scansione 192.168.1.13... 2 porte aperte

============================================================
  Target : 192.168.1.13 (192.168.1.13)
  Porte  : 8 scansionate
  Aperte : 2
============================================================
  PORTA    STATO      SERVIZIO     BANNER
  --------------------------------------------------------
  80       open       HTTP
  445      open       SMB
```

### JSON output format

```json
{
  "meta": {
    "timestamp": "2026-05-07T14:32:10Z",
    "total_hosts": 254,
    "hosts_with_open_ports": 3
  },
  "hosts": [
    {
      "target": "192.168.1.13",
      "ip": "192.168.1.13",
      "open_ports": [
        {
          "port": 80,
          "state": "open",
          "service": "HTTP",
          "banner": "HTTP/1.1 200 OK Server: Apache"
        }
      ]
    }
  ]
}
```

---

## Project structure

```
port-scanner/
├── main.py       # Entry point, CLI (argparse), CIDR parsing
├── scanner.py    # Core engine: socket, threading, banner grab
├── output.py     # Formatting: table and JSON
└── README.md
```

---

## Legal disclaimer

This tool is intended for use on systems you own or have explicit permission to scan. Unauthorized port scanning may be illegal in your jurisdiction. The author assumes no liability for misuse.

---

## Roadmap

- [ ] UDP scanning
- [ ] Service version detection (CPE)
- [ ] Web UI (Flask or FastAPI + Vue 3)
- [ ] Export to CSV and HTML report
- [ ] OUI lookup from MAC address
- [ ] Integration with Shodan / Censys API

---

## Author

Built by Mirko as part of a personal security tooling project.  
GitHub: [github.com/k0m1d3v](https://github.com/k0m1d3v)