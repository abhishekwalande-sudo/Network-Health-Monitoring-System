# Network Health Monitoring System

## Objective
Periodically check a list of hosts using ICMP ping and display availability, average response delay, packet loss, and threshold-based alerts. Optional simulated SNMP-style metrics demonstrate how management metrics could be displayed.

## Features
- Monitor multiple hostnames or IP addresses.
- Repeat monitoring cycles with a configurable interval.
- Estimate availability, round-trip delay, and packet loss using the OS ping utility.
- Generate alerts for no ping replies, high average delay, and high packet loss.
- Display latest status, delay history, and packet-loss history.
- Export history and alerts to CSV.
- Optional simulated CPU, memory, and interface-counter values clearly labelled SIMULATED.

## Run on Windows
```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL printed by Streamlit, usually http://localhost:8501.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Suggested demo
1. Use `127.0.0.1` first; it is your own computer's loopback address and normally responds to ping.
2. Optionally add a public host only if permitted; some networks block ping.
3. Use 3 packets per cycle and 2-3 cycles for a short demonstration.
4. Adjust delay/loss thresholds to demonstrate alert logic.
5. Export the history CSV.
6. Explain that SNMP-style fields are simulated; the program does not contact real SNMP agents.

## Concepts
ICMP Echo Request/Reply, availability monitoring, round-trip time (RTT), packet loss, threshold-based alerts, periodic checks, simulated SNMP metrics, CSV reporting.

## Limitations
Ping can be blocked by firewalls, so no reply does not prove a device or service is down. A few packets provide only a rough estimate of delay and loss. Ping output differs by operating system, so parsing is best-effort and should be verified on the presentation computer. Simulated SNMP fields are not actual device readings. Monitoring runs only while the app is running and a monitoring run is active; this is a lab demonstration, not a hardened 24/7 service.
