# Incident Response Report
## Rhysida Ransomware Attack — Lurie Children's Hospital
### IR Case: LCH-2024-001 | Analyst: Ashwatha Narayan | May 2026

---

## Executive Summary

This report documents the simulated incident response investigation of the
Rhysida ransomware attack on Ann & Robert H. Lurie Children's Hospital of
Chicago (January 26–31, 2024). The investigation uses confirmed TTPs from
CISA Advisory AA23-319A and simulates the detection and response capabilities
that should have been in place.

**Key Finding:** All 15 attack techniques across 10 attack phases were
successfully detected by the Wazuh SIEM within milliseconds of execution.
The 5-day undetected dwell time that occurred in reality would have been
reduced to under 1 minute with proper SIEM monitoring in place.

| Metric | Actual (Jan 2024) | Simulated (With SOC) |
|---|---|---|
| Detection Time | 5 days | < 1 minute |
| Techniques Detected | 0/15 | 15/15 |
| PHI Exfiltrated | 791,784 records | 0 (contained at T1078) |
| EHR Downtime | 4 months | < 24 hours |
| Patient Impact | Critical | Minimal |

---

## Incident Timeline

### Day 0 — January 26, 2024 (Initial Compromise)

**14:23 — T1566.001 — Spearphishing Initial Access**
Staff member jsmith@luriechildrens.org opened malicious attachment
`Invoice_Q4_2024.pdf.exe` delivered via phishing email from threat actor
infrastructure (185.220.101.47). Payload executed establishing initial foothold.

*Wazuh Alert: Rule 100101 Level 12 — INITIAL ACCESS DETECTED*

**14:31 — T1078 — VPN Authentication with Stolen Credentials**
Attacker used credentials harvested from phishing payload to authenticate
to Lurie VPN gateway from external IP 185.220.101.47.

*Wazuh Alert: Rule 100102 Level 13 — ANOMALOUS VPN LOGIN DETECTED*

**→ CONTAINMENT OPPORTUNITY #1:** Anomalous VPN login from new IP + new device
should have triggered MFA challenge and account lockout. Attack stopped here
with proper controls.

---

### Day 0-1 — Execution & Persistence

**T1059.001 — Encoded PowerShell C2 Staging**
Encoded PowerShell command executed on compromised workstation establishing
C2 communication channel.

*Wazuh Alert: Rule 100103 Level 13 — ENCODED POWERSHELL DETECTED*

**T1072 — PsExec Lateral Movement to Epic EHR**
PsExec used to execute payload on lurie-epic-server01 using service account
credentials LURIE\admin_svc.

*Wazuh Alert: Rule 100104 Level 13 — PSEXEC EXECUTION DETECTED*

**T1053.005 — Scheduled Task Persistence**
Malicious scheduled task `WindowsUpdateCheck` created for persistent access.

*Wazuh Alert: Rule 100105 Level 12 — SUSPICIOUS SCHEDULED TASK*

**T1136.001 — Backdoor Account Creation**
New local admin account `support_rhys` created on domain controller.

*Wazuh Alert: Rule 100106 Level 14 — NEW ADMIN ACCOUNT CREATED*

**→ CONTAINMENT OPPORTUNITY #2:** New local admin account creation on DC
is a critical alert. Immediate investigation and account lockdown would have
prevented privilege escalation.

---

### Day 1-2 — Privilege Escalation & Defense Evasion

**T1068 — Zerologon CVE-2020-1472**
Attacker exploited unpatched Zerologon vulnerability to obtain Domain Admin
privileges. This is the critical pivot point of the attack.

*Wazuh Alert: Rule 100107 Level 15 — CRITICAL: ZEROLOGON EXPLOIT DETECTED*

**→ CONTAINMENT OPPORTUNITY #3:** Zerologon exploit generates distinctive
network traffic. Patching CVE-2020-1472 (released August 2020) would have
prevented this entirely — 3.5 years after patch release.

**T1562.001 — Security Tools Disabled**
Windows Defender and EDR agent disabled via registry modification.

*Wazuh Alert: Rule 100108 Level 14 — SECURITY TOOLS DISABLED*

**T1070.001 — Event Log Clearing**
Windows Security and System event logs cleared to cover tracks.

*Wazuh Alert: Rule 100109 Level 14 — EVENT LOGS CLEARED*

---

### Day 2-4 — Credential Access, Discovery & Lateral Movement

**T1003.001 — LSASS Memory Dump**
LSASS process memory dumped using ProcDump to harvest domain credentials.

*Wazuh Alert: Rule 100110 Level 15 — CRITICAL: LSASS CREDENTIAL DUMP*

**T1018 — Network Reconnaissance**
Internal network 10.10.1.0/24 scanned to identify additional targets including
Epic EHR servers, file servers, and backup systems.

*Wazuh Alert: Rule 100111 Level 12 — INTERNAL NETWORK SCAN*

**T1083 — PHI Directory Enumeration**
PHI file shares on lurie-fileserver01 enumerated. 791,784 patient records
identified and staged for exfiltration.

*Wazuh Alert: Rule 100112 Level 14 — PHI FILE SHARE ACCESS*

**T1021.001 — RDP to Epic EHR Server**
Domain Admin credentials used to RDP directly to Epic EHR server
lurie-epic-server01.

*Wazuh Alert: Rule 100113 Level 13 — RDP LATERAL MOVEMENT*

---

### Day 5 — January 31, 2024 — Exfiltration & Impact

**T1048 — Mass PHI Exfiltration**
791,784 patient PHI records (47GB) exfiltrated to attacker C2 infrastructure
at 185.220.101.47 over encrypted channel.

*Wazuh Alert: Rule 100114 Level 15 — CRITICAL: MASS DATA EXFILTRATION*

**T1486 — Ransomware Deployment**
Rhysida ransomware deployed across all reachable systems. Epic EHR, MyChart,
email, and phone systems encrypted. Ransom note `CriticalBreachMessage.pdf`
dropped demanding 60 BTC ($3.4M).

*Wazuh Alert: Rule 100115 Level 15 — CRITICAL: RANSOMWARE DEPLOYMENT*

---

## Indicators of Compromise (IOCs)

### Network IOCs
| Type | Value | Context |
|---|---|---|
| IP | 185.220.101.47 | Attacker C2 / Initial Access |
| IP | 10.10.1.45 | Compromised internal host |
| Domain | luriechildrens-support[.]com | Phishing domain |

### File IOCs
| Type | Value | Context |
|---|---|---|
| Filename | Invoice_Q4_2024.pdf.exe | Phishing payload |
| Filename | CriticalBreachMessage.pdf | Rhysida ransom note |
| Filename | rhysida.exe | Ransomware binary |
| Process | ProcDump.exe | Credential harvesting tool |

### Account IOCs
| Type | Value | Context |
|---|---|---|
| Account | support_rhys | Backdoor admin account |
| Account | LURIE\admin_svc | Compromised service account |
| Account | jsmith | Initial phishing victim |

### CVE
| CVE | CVSS | Description |
|---|---|---|
| CVE-2020-1472 | 10.0 | Zerologon — unpatched DC |

---

## MITRE ATT&CK Mapping

| Phase | Technique | ID | Detected |
|---|---|---|---|
| Initial Access | Spearphishing Attachment | T1566.001 | ✅ |
| Initial Access | Valid Accounts | T1078 | ✅ |
| Execution | PowerShell | T1059.001 | ✅ |
| Execution | Software Deployment Tools | T1072 | ✅ |
| Persistence | Scheduled Task | T1053.005 | ✅ |
| Persistence | Create Local Account | T1136.001 | ✅ |
| Privilege Escalation | Exploitation CVE-2020-1472 | T1068 | ✅ |
| Defense Evasion | Disable Security Tools | T1562.001 | ✅ |
| Defense Evasion | Clear Event Logs | T1070.001 | ✅ |
| Credential Access | LSASS Memory Dump | T1003.001 | ✅ |
| Discovery | Remote System Discovery | T1018 | ✅ |
| Discovery | File Discovery | T1083 | ✅ |
| Lateral Movement | RDP | T1021.001 | ✅ |
| Exfiltration | Exfiltration Over Alternative Protocol | T1048 | ✅ |
| Impact | Data Encrypted for Impact | T1486 | ✅ |
| **Total** | | | **15/15 ✅** |

---

## Root Cause Analysis

### Primary Root Causes
1. **No MFA on VPN** — Stolen single-factor credentials enabled initial access
2. **Unpatched Zerologon (CVE-2020-1472)** — 3.5 years after patch release, DC unpatched
3. **No SIEM/SOC monitoring** — Zero detections during 5-day dwell time
4. **Flat network** — No segmentation allowed unrestricted lateral movement
5. **No EDR** — Malicious processes executed without detection

### Contributing Factors
- Overprivileged service accounts (LURIE\admin_svc)
- No anomaly detection on after-hours VPN logins
- No PHI access monitoring or DLP
- No immutable backups

---

## Containment & Eradication Steps

### Immediate Containment
1. Isolate compromised hosts from network
2. Block C2 IP 185.220.101.47 at firewall
3. Disable compromised accounts (jsmith, admin_svc, support_rhys)
4. Force password reset for all domain accounts
5. Revoke all active VPN sessions

### Eradication
1. Reimage all compromised endpoints
2. Patch CVE-2020-1472 immediately
3. Rebuild domain controller from clean backup
4. Rotate all service account credentials
5. Remove malicious scheduled tasks

### Recovery
1. Restore Epic EHR from last clean backup
2. Validate data integrity before bringing systems online
3. Monitor for re-infection for 30 days

---

## Lessons Learned

### What Went Wrong
1. 5-day dwell time — no monitoring meant no detection
2. Zerologon unpatched 3.5 years after release
3. Single-factor VPN authentication
4. No PHI access alerting

### What Would Have Worked
1. **SIEM with 24/7 monitoring** — all 15 techniques detected in simulation
2. **MFA on VPN** — would have stopped attack at T1078
3. **Patch management** — CVE-2020-1472 patch available since Aug 2020
4. **Network segmentation** — would have contained blast radius

### Connection to GRC Assessment
This IR investigation directly validates the findings of the companion
Lurie Children's Hospital GRC Assessment:

- DETECT function scored 1.0/5 → confirmed by 5-day undetected dwell time
- PROTECT PR.AA-01 gap → confirmed by single-factor VPN authentication
- PROTECT PR.IR-01 gap → confirmed by unrestricted lateral movement
- RECOVER RC.RP-01 gap → confirmed by 4-month EHR recovery time

*Full GRC assessment: https://github.com/Ashwatha4502/lurie-grc-assessment*

---

## Recommendations

| Priority | Control | Prevents |
|---|---|---|
| Critical | MFA on all remote access | T1078 — stops attack at entry |
| Critical | Patch management SLA 14 days | T1068 — Zerologon |
| Critical | 24/7 SIEM with EDR | All 15 techniques |
| Critical | Network segmentation | T1021.001 lateral movement |
| High | PAM for service accounts | T1072 PsExec abuse |
| High | PHI access monitoring | T1083 T1048 |
| High | Immutable backups | T1486 ransomware impact |

---

*Incident Response Report by Ashwatha Narayan*
*Tools: Wazuh SIEM 4.7 | MITRE ATT&CK Enterprise v14 | CISA AA23-319A*
*May 2026*
# root cause added
