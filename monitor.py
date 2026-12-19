"""Core logic for the Network Health Monitoring System."""
import platform
import re
import subprocess
import ipaddress
from datetime import datetime

def is_valid_target(target):
    """Validate an IPv4, IPv6 address or hostname."""
    if not isinstance(target, str):
        return False

    target = target.strip()

    if not target or len(target) > 253:
        return False

    try:
        ipaddress.ip_address(target)
        return True
    except ValueError:
        pass

    if re.fullmatch(r"[0-9.]+", target):
        return False

    hostname = target.rstrip(".")
    if not hostname:
        return False

    for label in hostname.split("."):
        if (
            not label
            or len(label) > 63
            or not re.fullmatch(
                r"[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?",
                label
            )
        ):
            return False

    return True

def parse_targets(text):
    """Parse comma/newline/semicolon separated targets, preserving order and removing duplicates."""
    if not text:
        return []
    return list(dict.fromkeys(x.strip() for x in re.split(r'[\n,;]+', text) if x.strip()))


def build_ping_command(target, count):
    system = platform.system().lower()
    if system == 'windows':
        return ['ping', '-n', str(count), '-w', '1500', target]
    if system == 'darwin':
        return ['ping', '-c', str(count), '-W', '1500', target]
    return ['ping', '-c', str(count), '-W', '2', target]


def parse_ping_output(output, returncode, sent_fallback):
    """Parse common Windows, Linux and macOS ping output."""
    text = output or ""

    win = re.search(
        r"Sent\s*=\s*(\d+).*?Received\s*=\s*(\d+).*?Lost\s*=\s*(\d+)\s*\((\d+)%\s*loss\)",
        text, re.I | re.S
    )
    unix = re.search(
        r"(\d+)\s+packets transmitted,\s*(\d+)\s+(?:packets )?received.*?(\d+(?:\.\d+)?)%\s*packet loss",
        text, re.I | re.S
    )

    match = win or unix
    if match:
        sent = int(match.group(1))
        received = int(match.group(2))
        loss = float(match.group(4) if win else match.group(3))
    else:
        sent = sent_fallback
        received = sent if returncode == 0 else 0
        loss = 0.0 if received == sent else 100.0

    avg = None
    match = re.search(
        r"(?:avg|Average)\s*=\s*(\d+(?:\.\d+)?)\s*ms",
        text, re.I
    )

    if match:
        avg = float(match.group(1))
    else:
        match = re.search(
            r"=\s*[\d.]+/([\d.]+)/[\d.]+/[\d.]+\s*ms",
            text
        )
        if match:
            avg = float(match.group(1))
        else:
            times = [
                float(value)
                for value in re.findall(
                    r"time[=<]\s*(\d+(?:\.\d+)?)\s*ms",
                    text, re.I
                )
            ]
            if times:
                avg = sum(times) / len(times)

    return {
        "sent": sent,
        "received": received,
        "packet_loss_pct": round(loss, 1),
        "avg_delay_ms": round(avg, 2) if avg is not None else None
    }

def ping_target(target, count=3, timeout_seconds=8):
    if not is_valid_target(target):
        return {
            'availability': 'UNKNOWN',
            'sent': count,
            'received': 0,
            'packet_loss_pct': 0.0,
            'avg_delay_ms': None,
            'details': 'Invalid IP address or hostname.'
        }

    try:
        result = subprocess.run(
            build_ping_command(target, count),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False
        )

        output = (result.stdout or '') + '\n' + (result.stderr or '')
        metrics = parse_ping_output(output, result.returncode, count)
        up = metrics['received'] > 0

        return {
            'availability': 'UP' if up else 'DOWN',
            **metrics,
            'details': 'Ping replies received.' if up
                       else 'No ping replies received.'
        }

    except FileNotFoundError:
        return {
            'availability': 'UNKNOWN',
            'sent': count,
            'received': 0,
            'packet_loss_pct': 100.0,
            'avg_delay_ms': None,
            'details': 'The ping command was not found.'
        }

    except subprocess.TimeoutExpired:
        return {
            'availability': 'UNKNOWN',
            'sent': count,
            'received': 0,
            'packet_loss_pct': 100.0,
            'avg_delay_ms': None,
            'details': 'Ping command timed out.'
        }



def classify_health(metrics, delay_threshold_ms, loss_threshold_pct):
    """Classify a monitored host using availability and performance."""
    availability = metrics.get("availability")

    if availability == "UNKNOWN":
        return "Unknown"
    if availability == "DOWN":
        return "Unreachable"

    delay = metrics.get("avg_delay_ms")
    loss = metrics.get("packet_loss_pct", 0)

    if (
        (delay is not None and delay > delay_threshold_ms)
        or loss >= loss_threshold_pct
    ):
        return "Degraded"

    return "Healthy"


def run_monitoring_cycle(targets, ping_count=3, delay_threshold_ms=150, loss_threshold_pct=30):
    records, alerts = [], []
    timestamp = datetime.now().astimezone().isoformat(timespec='seconds')
    for target in targets:
        metrics = ping_target(target, count=ping_count)
        row_alerts = []
        if metrics['availability'] == 'DOWN': row_alerts.append('DEVICE_UNAVAILABLE')
        if metrics['avg_delay_ms'] is not None and metrics['avg_delay_ms'] > delay_threshold_ms: row_alerts.append('HIGH_DELAY')
        if metrics['packet_loss_pct'] >= loss_threshold_pct: row_alerts.append('HIGH_PACKET_LOSS')
        records.append({
            'timestamp': timestamp,
            'target': target,
            **metrics,
            'health_status': classify_health(
                metrics, delay_threshold_ms, loss_threshold_pct
            ),
            'alerts': ', '.join(row_alerts) if row_alerts else 'None'
        })
        for kind in row_alerts:
            alerts.append({'timestamp': timestamp, 'target': target, 'alert': kind, 'availability': metrics['availability'], 'avg_delay_ms': metrics['avg_delay_ms'], 'packet_loss_pct': metrics['packet_loss_pct'], 'details': metrics['details']})
    return records, alerts


def simulate_snmp_metrics(target, cycle_number=0):
    """Illustrative metrics only; no real SNMP request is made."""
    seed = sum(map(ord, target)) + int(cycle_number) * 17
    return {'snmp_mode': 'SIMULATED', 'snmp_cpu_pct': (seed * 7) % 101, 'snmp_memory_pct': (seed * 11) % 101, 'snmp_interface_in_octets': (seed * 12345) % 10000000}
