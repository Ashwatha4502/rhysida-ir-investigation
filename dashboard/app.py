import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import subprocess
import re

st.set_page_config(
    page_title="Rhysida IR Investigation",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Rhysida Ransomware — Incident Response Investigation")
st.caption("Lurie Children's Hospital | January 2024 | CISA AA23-319A | Wazuh SIEM | MITRE ATT&CK")

# --- Metrics ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Attack Techniques", "15", delta="All detected ✅")
col2.metric("Detection Rate", "100%", delta="15/15 techniques")
col3.metric("Dwell Time (Actual)", "5 Days", delta="Would be < 1 min with SOC")
col4.metric("PHI Records at Risk", "791,784", delta="Exfiltrated in reality")

st.divider()

# --- Attack phases data ---
phases = pd.DataFrame([
    {'Phase': 'Initial Access', 'Technique': 'T1566.001', 'Name': 'Spearphishing Attachment', 'Level': 12, 'Severity': 'High'},
    {'Phase': 'Initial Access', 'Technique': 'T1078', 'Name': 'Valid Accounts VPN', 'Level': 13, 'Severity': 'High'},
    {'Phase': 'Execution', 'Technique': 'T1059.001', 'Name': 'PowerShell Execution', 'Level': 13, 'Severity': 'High'},
    {'Phase': 'Execution', 'Technique': 'T1072', 'Name': 'PsExec Remote Execution', 'Level': 13, 'Severity': 'High'},
    {'Phase': 'Persistence', 'Technique': 'T1053.005', 'Name': 'Scheduled Task', 'Level': 12, 'Severity': 'High'},
    {'Phase': 'Persistence', 'Technique': 'T1136.001', 'Name': 'New Admin Account', 'Level': 14, 'Severity': 'High'},
    {'Phase': 'Privilege Escalation', 'Technique': 'T1068', 'Name': 'Zerologon CVE-2020-1472', 'Level': 15, 'Severity': 'Critical'},
    {'Phase': 'Defense Evasion', 'Technique': 'T1562.001', 'Name': 'Disable Security Tools', 'Level': 14, 'Severity': 'High'},
    {'Phase': 'Defense Evasion', 'Technique': 'T1070.001', 'Name': 'Clear Event Logs', 'Level': 14, 'Severity': 'High'},
    {'Phase': 'Credential Access', 'Technique': 'T1003.001', 'Name': 'LSASS Memory Dump', 'Level': 15, 'Severity': 'Critical'},
    {'Phase': 'Discovery', 'Technique': 'T1018', 'Name': 'Network Scan', 'Level': 12, 'Severity': 'High'},
    {'Phase': 'Discovery', 'Technique': 'T1083', 'Name': 'PHI Enumeration', 'Level': 14, 'Severity': 'High'},
    {'Phase': 'Lateral Movement', 'Technique': 'T1021.001', 'Name': 'RDP to Epic EHR', 'Level': 13, 'Severity': 'High'},
    {'Phase': 'Exfiltration', 'Technique': 'T1048', 'Name': 'PHI Exfiltration', 'Level': 15, 'Severity': 'Critical'},
    {'Phase': 'Impact', 'Technique': 'T1486', 'Name': 'Ransomware Encryption', 'Level': 15, 'Severity': 'Critical'},
])

col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("📊 Attack Chain — Alert Severity by Phase")
    fig = px.bar(phases, x='Phase', y='Level', color='Severity',
                 color_discrete_map={'Critical': '#e74c3c', 'High': '#f39c12'},
                 hover_data=['Technique', 'Name'],
                 title='Wazuh Alert Level by Attack Phase',
                 range_y=[0, 16])
    fig.add_hline(y=15, line_dash="dash", line_color="red",
                  annotation_text="Critical Threshold")
    fig.update_layout(height=350, paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.subheader("🎯 Phase Breakdown")
    phase_counts = phases['Phase'].value_counts().reset_index()
    phase_counts.columns = ['Phase', 'Count']
    fig2 = px.pie(phase_counts, values='Count', names='Phase',
                  hole=0.4, title='Techniques by Phase')
    fig2.update_layout(height=350, paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# --- Attack Timeline ---
st.subheader("📅 Attack Timeline — 5 Day Dwell Period")
timeline = pd.DataFrame([
    {'Day': 'Jan 26', 'Event': 'Phishing Email', 'Phase': 'Initial Access', 'Order': 1},
    {'Day': 'Jan 26', 'Event': 'VPN Login', 'Phase': 'Initial Access', 'Order': 2},
    {'Day': 'Jan 26', 'Event': 'PowerShell C2', 'Phase': 'Execution', 'Order': 3},
    {'Day': 'Jan 26', 'Event': 'PsExec Epic', 'Phase': 'Execution', 'Order': 4},
    {'Day': 'Jan 27', 'Event': 'Persistence', 'Phase': 'Persistence', 'Order': 5},
    {'Day': 'Jan 27', 'Event': 'New Account', 'Phase': 'Persistence', 'Order': 6},
    {'Day': 'Jan 28', 'Event': 'Zerologon', 'Phase': 'Privilege Escalation', 'Order': 7},
    {'Day': 'Jan 28', 'Event': 'Disable AV', 'Phase': 'Defense Evasion', 'Order': 8},
    {'Day': 'Jan 29', 'Event': 'LSASS Dump', 'Phase': 'Credential Access', 'Order': 9},
    {'Day': 'Jan 29', 'Event': 'Network Scan', 'Phase': 'Discovery', 'Order': 10},
    {'Day': 'Jan 30', 'Event': 'PHI Access', 'Phase': 'Discovery', 'Order': 11},
    {'Day': 'Jan 30', 'Event': 'RDP Lateral', 'Phase': 'Lateral Movement', 'Order': 12},
    {'Day': 'Jan 31', 'Event': 'Exfiltration', 'Phase': 'Exfiltration', 'Order': 13},
    {'Day': 'Jan 31', 'Event': 'Ransomware', 'Phase': 'Impact', 'Order': 14},
])

fig3 = px.scatter(timeline, x='Day', y='Order', color='Phase',
                  text='Event', size_max=15,
                  title='5-Day Attack Timeline (Jan 26-31, 2024)')
fig3.update_traces(textposition='top center', marker_size=12)
fig3.update_layout(height=350, paper_bgcolor='rgba(0,0,0,0)',
                   plot_bgcolor='rgba(0,0,0,0)')
st.plotly_chart(fig3, use_container_width=True)

st.divider()

# --- MITRE ATT&CK Table ---
st.subheader("🛡️ MITRE ATT&CK Detection Coverage")
st.dataframe(
    phases[['Phase', 'Technique', 'Name', 'Level', 'Severity']].assign(
        Detected='✅ Yes'
    ),
    use_container_width=True,
    hide_index=True
)

st.divider()

# --- IOCs ---
st.subheader("🔍 Indicators of Compromise (IOCs)")
iocs = pd.DataFrame([
    {'Type': 'IP', 'Value': '185.220.101.47', 'Context': 'Attacker C2 / Initial Access', 'Risk': 'Critical'},
    {'Type': 'IP', 'Value': '10.10.1.45', 'Context': 'Compromised internal host', 'Risk': 'Critical'},
    {'Type': 'Domain', 'Value': 'luriechildrens-support[.]com', 'Context': 'Phishing domain', 'Risk': 'Critical'},
    {'Type': 'File', 'Value': 'Invoice_Q4_2024.pdf.exe', 'Context': 'Phishing payload', 'Risk': 'Critical'},
    {'Type': 'File', 'Value': 'CriticalBreachMessage.pdf', 'Context': 'Rhysida ransom note', 'Risk': 'High'},
    {'Type': 'Account', 'Value': 'support_rhys', 'Context': 'Backdoor admin account', 'Risk': 'Critical'},
    {'Type': 'CVE', 'Value': 'CVE-2020-1472', 'Context': 'Zerologon — unpatched DC', 'Risk': 'Critical'},
])
st.dataframe(iocs, use_container_width=True, hide_index=True)

st.divider()

# --- Comparison ---
st.subheader("⚡ Reality vs SOC-Monitored Response")
comparison = pd.DataFrame([
    {'Metric': 'Detection Time', 'Without SOC (Reality)': '5 days', 'With SOC (Simulated)': '< 1 minute'},
    {'Metric': 'Techniques Detected', 'Without SOC (Reality)': '0/15', 'With SOC (Simulated)': '15/15'},
    {'Metric': 'PHI Exfiltrated', 'Without SOC (Reality)': '791,784 records', 'With SOC (Simulated)': '0 records'},
    {'Metric': 'EHR Downtime', 'Without SOC (Reality)': '4 months', 'With SOC (Simulated)': '< 24 hours'},
    {'Metric': 'Ransom Demanded', 'Without SOC (Reality)': '$3.4M (60 BTC)', 'With SOC (Simulated)': '$0'},
])
st.dataframe(comparison, use_container_width=True, hide_index=True)

st.divider()
st.caption("Investigation by Ashwatha Narayan | Wazuh 4.7 | MITRE ATT&CK v14 | CISA AA23-319A | May 2026 | github.com/Ashwatha4502")
# mitre heatmap
