# Network Health Monitoring System

**Course:** Computer Networks Laboratory  
**Project title:** Network Health Monitoring System  
**Team:** Pouras Thamke, Arnav, Abhishek, Ameya

## Abstract
This Python-based educational application periodically checks a list of hosts using ICMP ping. It reports estimated availability, average response delay, and packet loss. Configurable thresholds generate alerts when a device does not reply, delay is high, or packet loss crosses the selected threshold. Optional simulated SNMP-style metrics display illustrative CPU, memory, and interface-counter values. Results are visualized and exportable to CSV.

## Problem statement
Network administrators need to observe whether devices respond and whether delay or packet loss is increasing. Manual checks are repetitive. This project automates repeated ping checks for a list of targets and displays observations in one dashboard.

## Objectives
- Monitor multiple hosts over repeated cycles.
- Estimate availability from ICMP ping replies.
- Measure response delay from ping round-trip-time summaries.
- Estimate packet loss from sent and received requests.
- Generate alerts for unavailable hosts, high delay, and high packet loss.
- Demonstrate SNMP-style metrics with explicitly simulated data.
- Visualize history and export results to CSV.

## Technologies
Python, Streamlit, pandas, subprocess, unittest and mock.

## Architecture and working
The user enters hosts and monitoring settings in the Streamlit UI. For each cycle, the monitoring module invokes the operating system's ping utility for every target. It parses the output to estimate packets sent/received, loss percentage, and average delay. The program marks a target UP when at least one reply arrives, or DOWN when no replies arrive. It compares results with configured thresholds, creates alerts, repeats after the selected interval, and displays latest status, history charts, and CSV downloads. Optional SNMP-style fields are simulated only.

## Networking concepts
**ICMP:** Ping commonly uses ICMP Echo Request and Echo Reply messages.  
**Availability:** UP means at least one ping reply arrived in that cycle. DOWN means no replies arrived; this is not proof all services on the device are down.  
**Response delay:** Average ping round-trip time in milliseconds, not application response time.  
**Packet loss:** Percentage of sent ping requests without a received reply, based on the ping utility summary.  
**SNMP:** Simple Network Management Protocol is used to read management information from devices. This project does not query a real SNMP agent; its CPU, memory, and interface-counter values are illustrative simulated data.

## Testing
Run `python -m unittest discover -s tests -v`. Automated tests use mocked ping results to test parsing, target handling, and alert generation. Complete the manual tests below and fill in actual results from your computer before submission.

| Test | Expected behaviour | Actual result |
|---|---|---|
| Loopback `127.0.0.1` | Usually UP, low delay, no loss | Fill after testing |
| Permitted reachable host | UP if ping replies are allowed | Fill after testing |
| Unresponsive or ICMP-filtered target | No replies; interpret cautiously | Fill after testing |
| Low delay threshold | HIGH_DELAY when parsed average exceeds threshold | Fill after testing |
| Packet-loss threshold | HIGH_PACKET_LOSS when loss meets/exceeds threshold | Fill after testing |
| Simulated SNMP enabled | Metrics appear labelled SIMULATED | Fill after testing |

## Limitations
ICMP can be filtered; a small number of pings is a rough estimate; ping output varies by operating system; simulated SNMP data are not real measurements; monitoring stops when the app/run stops. This is a lab demonstration rather than a production 24/7 monitoring service.

## Future enhancements
Real SNMP integration with authorized agents, persistent storage, background service, notifications, improved platform-specific parsers, and availability-percentage reports.

## Conclusion
The system demonstrates periodic network health monitoring with ICMP, showing availability, response delay, packet loss, and threshold-based alerts in a dashboard. Simulated SNMP-style metrics introduce the concept of management data without claiming to measure real device internals.

## Team contribution
Update these suggested roles to reflect actual work completed: Pouras—dashboard integration; Arnav—ICMP and availability concepts; Abhishek—delay/loss and alert logic; Ameya—testing, screenshots, and report coordination.
