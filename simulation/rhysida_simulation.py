import socket
import json
import time
from datetime import datetime, timedelta

WAZUH_HOST = '127.0.0.1'
WAZUH_PORT = 514
HOSTNAME = 'lurie-win-dc01'

def send_event(message, delay=0.1):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    timestamp = datetime.now().strftime('%b %d %H:%M:%S')
    syslog = f"<134>{timestamp} {HOSTNAME} RHYSIDA_SIM: {json.dumps(message)}"
    sock.sendto(syslog.encode(), (WAZUH_HOST, WAZUH_PORT))
    sock.close()
    print(f"[{message['phase']}] {message['technique']} — {message['description']}")
    time.sleep(delay)

print("\n=== Rhysida Ransomware Attack Simulation ===")
print(f"Target: {HOSTNAME} (Lurie Children's Hospital DC)")
print("Source: CISA Advisory AA23-319A\n")

# PHASE 1 — INITIAL ACCESS (Jan 26, 2024)
# T1566 — Phishing: Spearphishing Attachment
send_event({
    "phase": "INITIAL_ACCESS",
    "technique": "T1566.001",
    "name": "Spearphishing Attachment",
    "src_ip": "185.220.101.47",
    "dst_host": HOSTNAME,
    "user": "jsmith@luriechildrens.org",
    "file": "Invoice_Q4_2024.pdf.exe",
    "description": "Phishing email with malicious attachment opened by staff",
    "att_flag": 1
})

# T1078 — Valid Accounts (VPN access)
send_event({
    "phase": "INITIAL_ACCESS",
    "technique": "T1078",
    "name": "Valid Accounts — VPN",
    "src_ip": "185.220.101.47",
    "dst_host": "lurie-vpn-gateway",
    "user": "jsmith",
    "description": "Stolen credentials used to authenticate via external VPN",
    "att_flag": 1
})

# PHASE 2 — EXECUTION
# T1059.001 — PowerShell
send_event({
    "phase": "EXECUTION",
    "technique": "T1059.001",
    "name": "PowerShell Execution",
    "src_ip": "10.10.1.45",
    "dst_host": HOSTNAME,
    "user": "jsmith",
    "command": "powershell.exe -enc JABjAGwAaQBlAG4AdA...",
    "description": "Encoded PowerShell command executed for C2 staging",
    "att_flag": 1
})

# T1072 — Software Deployment Tools (PsExec)
send_event({
    "phase": "EXECUTION",
    "technique": "T1072",
    "name": "PsExec Remote Execution",
    "src_ip": "10.10.1.45",
    "dst_host": "lurie-epic-server01",
    "user": "LURIE\\admin_svc",
    "description": "PsExec used to execute payload on Epic EHR server",
    "att_flag": 1
})

# PHASE 3 — PERSISTENCE
# T1053.005 — Scheduled Task
send_event({
    "phase": "PERSISTENCE",
    "technique": "T1053.005",
    "name": "Scheduled Task Creation",
    "src_ip": "10.10.1.45",
    "dst_host": HOSTNAME,
    "task_name": "WindowsUpdateCheck",
    "description": "Malicious scheduled task created for persistence",
    "att_flag": 1
})

# T1136.001 — Local Account Creation
send_event({
    "phase": "PERSISTENCE",
    "technique": "T1136.001",
    "name": "New Local Account Created",
    "src_ip": "10.10.1.45",
    "dst_host": HOSTNAME,
    "user": "support_rhys",
    "description": "Backdoor local admin account created by attacker",
    "att_flag": 1
})

# PHASE 4 — PRIVILEGE ESCALATION
# T1068 — Zerologon CVE-2020-1472
send_event({
    "phase": "PRIVILEGE_ESCALATION",
    "technique": "T1068",
    "name": "Zerologon CVE-2020-1472",
    "src_ip": "10.10.1.45",
    "dst_host": "lurie-dc01",
    "cve": "CVE-2020-1472",
    "description": "Zerologon exploit used to gain Domain Admin privileges",
    "att_flag": 1
})

# PHASE 5 — DEFENSE EVASION
# T1562.001 — Disable Windows Defender
send_event({
    "phase": "DEFENSE_EVASION",
    "technique": "T1562.001",
    "name": "Disable Security Tools",
    "src_ip": "10.10.1.45",
    "dst_host": HOSTNAME,
    "description": "Windows Defender and EDR agent disabled via registry",
    "att_flag": 1
})

# T1070.001 — Clear Windows Event Logs
send_event({
    "phase": "DEFENSE_EVASION",
    "technique": "T1070.001",
    "name": "Clear Windows Event Logs",
    "src_ip": "10.10.1.45",
    "dst_host": HOSTNAME,
    "description": "Windows Security and System event logs cleared",
    "att_flag": 1
})

# PHASE 6 — CREDENTIAL ACCESS
# T1003.001 — LSASS Memory Dump
send_event({
    "phase": "CREDENTIAL_ACCESS",
    "technique": "T1003.001",
    "name": "LSASS Memory Dump",
    "src_ip": "10.10.1.45",
    "dst_host": HOSTNAME,
    "tool": "ProcDump",
    "description": "LSASS memory dumped using ProcDump for credential harvesting",
    "att_flag": 1
})

# PHASE 7 — DISCOVERY
# T1018 — Remote System Discovery
send_event({
    "phase": "DISCOVERY",
    "technique": "T1018",
    "name": "Network Scanning",
    "src_ip": "10.10.1.45",
    "dst_host": "10.10.1.0/24",
    "description": "Internal network scanned to identify additional targets",
    "att_flag": 1
})

# T1083 — File and Directory Discovery
send_event({
    "phase": "DISCOVERY",
    "technique": "T1083",
    "name": "PHI Directory Enumeration",
    "src_ip": "10.10.1.45",
    "dst_host": "lurie-fileserver01",
    "path": "\\\\fileserver\\PHI\\patients\\",
    "description": "PHI file shares enumerated — 791784 patient records identified",
    "att_flag": 1
})

# PHASE 8 — LATERAL MOVEMENT
# T1021.001 — RDP Lateral Movement
send_event({
    "phase": "LATERAL_MOVEMENT",
    "technique": "T1021.001",
    "name": "RDP Lateral Movement",
    "src_ip": "10.10.1.45",
    "dst_host": "lurie-epic-server01",
    "user": "LURIE\\domain_admin",
    "description": "RDP used to move laterally to Epic EHR server",
    "att_flag": 1
})

# PHASE 9 — EXFILTRATION
# T1048 — Exfiltration over alternative protocol
send_event({
    "phase": "EXFILTRATION",
    "technique": "T1048",
    "name": "PHI Exfiltration",
    "src_ip": "10.10.1.45",
    "dst_ip": "185.220.101.47",
    "bytes": "47382910293",
    "description": "791784 patient PHI records exfiltrated to attacker C2 server",
    "att_flag": 1
})

# PHASE 10 — IMPACT
# T1486 — Data Encrypted for Impact
send_event({
    "phase": "IMPACT",
    "technique": "T1486",
    "name": "Ransomware Encryption",
    "src_ip": "10.10.1.45",
    "dst_host": "ALL_HOSTS",
    "ransom_note": "CriticalBreachMessage.pdf",
    "btc_address": "REDACTED",
    "description": "Rhysida ransomware deployed — all systems encrypted, Epic EHR offline",
    "att_flag": 1
})

print("\n=== Simulation Complete ===")
print(f"Total attack events: 15")
print(f"Phases covered: Initial Access → Execution → Persistence → PrivEsc → Defense Evasion → Credential Access → Discovery → Lateral Movement → Exfiltration → Impact")
print(f"MITRE ATT&CK techniques: T1566.001, T1078, T1059.001, T1072, T1053.005, T1136.001, T1068, T1562.001, T1070.001, T1003.001, T1018, T1083, T1021.001, T1048, T1486")
# added CISA AA23-319A TTP mapping
