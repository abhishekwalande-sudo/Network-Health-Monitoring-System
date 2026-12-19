
import time
import pandas as pd
import streamlit as st

from monitor import (
    parse_targets,
    run_monitoring_cycle,
    simulate_snmp_metrics,
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Network Health Monitor",
    page_icon="📡",
    layout="wide",
)

st.title("📡 Network Health Monitoring System")

st.caption(
    "Periodic monitoring of host availability, response delay, "
    "packet loss, and alerts."
)

# st.info(
#     "Educational lab project. ICMP uses your computer's ping command. "
#     "SNMP-style metrics are simulated and are not real SNMP measurements."
# )

# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

if "alerts" not in st.session_state:
    st.session_state.alerts = []

# ---------------- SIDEBAR SETTINGS ----------------

with st.sidebar:
    st.header("Monitoring Settings")

    targets_text = st.text_area(
        "Devices / hosts (one per line)",
        value="127.0.0.1\n8.8.8.8",
        height=110,
    )

    interval = st.number_input(
        "Interval between cycles (seconds)",
        min_value=5,
        max_value=300,
        value=15,
        step=5,
    )

    cycles = st.number_input(
        "Monitoring cycles",
        min_value=1,
        max_value=100,
        value=4,
        step=1,
    )

    ping_count = st.number_input(
        "ICMP packets per cycle",
        min_value=1,
        max_value=5,
        value=3,
        step=1,
    )

    delay_threshold = st.number_input(
        "Delay alert threshold (ms)",
        min_value=1,
        max_value=5000,
        value=150,
        step=10,
    )

    loss_threshold = st.slider(
        "Packet-loss alert threshold (%)",
        min_value=0,
        max_value=100,
        value=30,
        step=5,
    )

    include_snmp = st.checkbox(
        "Include simulated SNMP-style metrics",
        value=True,
    )

    start = st.button(
        "Start Monitoring",
        type="primary",
        use_container_width=True,
    )

# ---------------- WORKFLOW ----------------

st.markdown(
    "**Workflow:** Enter targets → Run ICMP checks → "
    "Calculate availability, delay and packet loss → "
    "Generate alerts → View charts and export CSV."
)

# ---------------- START MONITORING ----------------

if start:
    try:
        targets = parse_targets(targets_text)
    except Exception as error:
        st.error(f"Could not process the target list: {error}")
        st.stop()

    if not targets:
        st.error("Enter at least one valid hostname or IP address.")
        st.stop()

    # Reset previous results for a fresh run
    st.session_state.history = []
    st.session_state.alerts = []

    progress = st.progress(0, text="Starting monitoring...")
    status = st.empty()

    failed_cycles = 0

    for cycle in range(int(cycles)):
        status.write(
            f"Monitoring cycle {cycle + 1} of {int(cycles)}"
        )

        try:
            rows, cycle_alerts = run_monitoring_cycle(
                targets,
                int(ping_count),
                float(delay_threshold),
                float(loss_threshold),
            )

            # Optional demonstration metrics
            if include_snmp:
                for row in rows:
                    row.update(
                        simulate_snmp_metrics(
                            row["target"],
                            cycle,
                        )
                    )

            st.session_state.history.extend(rows)
            st.session_state.alerts.extend(cycle_alerts)

        except Exception as error:
            failed_cycles += 1
            st.warning(
                f"Cycle {cycle + 1} failed: {error}"
            )

        progress.progress(
            (cycle + 1) / int(cycles)
        )

        if cycle < int(cycles) - 1:
            time.sleep(int(interval))

    if failed_cycles == 0:
        status.success("Monitoring run completed successfully.")
    else:
        status.warning(
            f"Monitoring finished with {failed_cycles} failed cycle(s)."
        )

# ---------------- DISPLAY RESULTS ----------------

history = st.session_state.history
alerts = st.session_state.alerts

if history:
    # Keep the most recent result for each host
    latest = {}

    for row in history:
        latest[row["target"]] = row

    latest_rows = list(latest.values())

    online = sum(
        row.get("availability") == "UP"
        for row in latest_rows
    )

    delays = [
        row["avg_delay_ms"]
        for row in latest_rows
        if row.get("avg_delay_ms") is not None
    ]

    # Summary metrics
    st.subheader("Monitoring Summary")

    a, b, c, d = st.columns(4)

    a.metric(
        "Devices Monitored",
        len(latest_rows),
    )

    b.metric(
        "Available",
        online,
    )

    c.metric(
        "Unavailable / No Reply",
        len(latest_rows) - online,
    )

    d.metric(
        "Average Delay",
        f"{sum(delays) / len(delays):.1f} ms"
        if delays
        else "N/A",
    )

    # Latest status table
    st.subheader("Latest Device Status")

    df = pd.DataFrame(latest_rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    # Monitoring history
    hist = pd.DataFrame(history)

    st.subheader("Average Response Delay (ms)")

    if {"timestamp", "target", "avg_delay_ms"}.issubset(
        hist.columns
    ):
        delay_data = hist.pivot_table(
            index="timestamp",
            columns="target",
            values="avg_delay_ms",
            aggfunc="mean",
        )

        if not delay_data.empty:
            st.line_chart(delay_data)
        else:
            st.caption("No response-delay data is available.")

    st.subheader("Packet Loss (%)")

    if {"timestamp", "target", "packet_loss_pct"}.issubset(
        hist.columns
    ):
        loss_data = hist.pivot_table(
            index="timestamp",
            columns="target",
            values="packet_loss_pct",
            aggfunc="mean",
        )

        if not loss_data.empty:
            st.line_chart(loss_data)
        else:
            st.caption("No packet-loss data is available.")

    # Alerts
    st.subheader("Alerts")

    if alerts:
        alert_df = pd.DataFrame(alerts)

        st.dataframe(
            alert_df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download Alerts (CSV)",
            data=alert_df.to_csv(index=False).encode("utf-8"),
            file_name="network_health_alerts.csv",
            mime="text/csv",
        )
    else:
        st.success(
            "No threshold alerts were generated during this run."
        )

    # Export complete history
    st.download_button(
        "Download Monitoring History (CSV)",
        data=hist.to_csv(index=False).encode("utf-8"),
        file_name="network_health_history.csv",
        mime="text/csv",
    )

else:
    st.caption(
        "Configure targets in the sidebar and click "
        "'Start Monitoring' to collect results."
    )

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Limitations: ICMP may be filtered by firewalls. "
    "Ping-derived availability is only an estimate. "
    "SNMP-style metrics are simulated for demonstration "
    "and do not represent real device measurements."
)
