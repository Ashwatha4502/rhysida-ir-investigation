# Rhysida Ransomware — Incident Response Investigation

A simulated SOC investigation of the Rhysida ransomware attack on Ann & Robert H. Lurie Children's Hospital (January 2024), built from the confirmed TTPs in **CISA Advisory AA23-319A**.

In reality, Rhysida operated undetected inside Lurie's network for five days — there was no monitoring to trip. This lab reconstructs the full attack chain and demonstrates that **every one of the 15 confirmed techniques generates a high-severity Wazuh alert (levels 12–15) within seconds of execution** when rule coverage exists. The gap at Lurie wasn't detectability — it was the absence of any detection at all.

![Investigation dashboard](docs/dashboard_preview.png)

---

## What this demonstrates

| | Lurie in reality | This lab |
|---|---|---|
| Monitoring in place | None — no SOC, no SIEM | Wazuh 4.7.5 with 15 custom rules |
| Techniques detected | 0 of 15 | 15 of 15 generate alerts |
| Time to first alert | Never (5-day dwell, discovered by impact) | Seconds after each simulated technique |

The right column is a controlled simulation, not a counterfactual claim about how the real incident would have unfolded — real attackers adapt, and detection is only the first step of response. What it establishes is that all 15 TTPs used in this attack were individually detectable with published, deployable rule logic.

## Attack chain — 15 MITRE ATT&CK techniques

| Phase | Technique | ID | Wazuh level |
|---|---|---|---|
| Initial Access | Spearphishing Attachment | T1566.001 | 12 |
| Initial Access | Valid Accounts (VPN) | T1078 | 13 |
| Execution | PowerShell | T1059.001 | 13 |
| Execution | PsExec | T1072 | 13 |
| Persistence | Scheduled Task | T1053.005 | 12 |
| Persistence | New Local Account | T1136.001 | 14 |
| Privilege Escalation | Zerologon (CVE-2020-1472) | T1068 | 15 |
| Defense Evasion | Disable Security Tools | T1562.001 | 14 |
| Defense Evasion | Clear Event Logs | T1070.001 | 14 |
| Credential Access | LSASS Memory Dump | T1003.001 | 15 |
| Discovery | Network Scan | T1018 | 12 |
| Discovery | PHI Enumeration | T1083 | 14 |
| Lateral Movement | RDP to Epic EHR | T1021.001 | 13 |
| Exfiltration | PHI Exfiltration | T1048 | 15 |
| Impact | Ransomware Encryption | T1486 | 15 |

## Repository structure

```
rhysida-ir-investigation/
├── simulation/
│   └── rhysida_simulation.py     # Attack simulation from CISA AA23-319A TTPs
├── rules/
│   └── rhysida_rules.xml         # 15 custom Wazuh detection rules
├── investigation/
│   └── incident_report.md        # Full IR report: timeline, IOCs, root cause
├── dashboard/
│   └── app.py                    # Streamlit investigation dashboard
└── README.md
```

## Run it yourself

```bash
# 1. Ensure Wazuh is running
sudo systemctl status wazuh-manager

# 2. Deploy detection rules
sudo cp rules/rhysida_rules.xml /var/ossec/etc/rules/
sudo systemctl restart wazuh-manager

# 3. Run the attack simulation
python3 simulation/rhysida_simulation.py

# 4. Check alerts
sudo grep -E "T1566|T1078|T1486" /var/ossec/logs/alerts/alerts.log

# 5. Launch the dashboard
streamlit run dashboard/app.py
```

## Tech stack

Wazuh 4.7.5 · 15 custom XML rules mapped to MITRE ATT&CK v14 · Python 3 simulation of CISA AA23-319A TTPs · Streamlit + Plotly dashboard

## This project is part of a trilogy

1. [Lurie GRC Assessment](https://github.com/Ashwatha4502/lurie-grc-assessment) — can you assess risk?
2. [Lurie TPRM Framework](https://github.com/Ashwatha4502/lurie-tprm) — can you manage vendor risk?
3. **Rhysida IR Investigation** — can you detect and respond? *(this repo)*

---

**Ashwatha Narayan Raman** · MS Cybersecurity, Northeastern University
[LinkedIn](https://linkedin.com/in/ashwathanarayan) · raman.as@northeastern.edu

*Based on CISA Advisory AA23-319A (updated April 2025) · MITRE ATT&CK Enterprise v14*
