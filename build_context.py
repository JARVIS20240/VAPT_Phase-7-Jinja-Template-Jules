import json
import shutil
import os

def get_sample_context():
    return {
        "report": {
            "company_name": "Cybersecurity Umbrella",
            "report_title": "Security Assessment Findings Report",
            "report_date_month": "March",
            "report_date_day": "9",
            "report_date_year": "2026",
            "project_code": "DC-001",
            "report_version": "1.0",
            "client_name": "DEMO CORP",
            "client_contact_name": "Jane Doe",
            "client_contact_title": "CISO",
            "client_contact_email": "jane.doe@democorp.com",
            "lead_tester_name": "Nilesh Tank",
            "lead_tester_title": "Lead Penetration Tester",
            "lead_tester_email": "nilesh@cybersecurityumbrella.com",
            "assessment_start_date": "March 1st, 2026",
            "assessment_end_date": "March 15th, 2026",
            "testing_duration": "14 Days",
            "penetration_tests": [
                {
                    "type": "Internal Network PT",
                    "scope_details": "Internal corporate network, employee subnets, server VLANs.",
                    "potential_impact_examples": "unauthorized access, privilege escalation, and data exfiltration",
                    "scope_exclusions": [
                        "Production database cluster (10.0.50.x)",
                        "Mainframe system"
                    ],
                    "client_allowances": [
                        "Testing allowed during business hours",
                        "Active directory enumeration permitted"
                    ],
                    "testing_activities": [
                        "Vulnerability scanning with Nessus",
                        "Active Directory privilege escalation checks",
                        "SMB relay and poisoning attacks"
                    ],
                    "finding_categories": [
                        "Weak Password Policies",
                        "Missing Patches",
                        "Insecure Protocols (SMBv1)"
                    ],
                    "severity_counts": {
                        "critical": 1,
                        "high": 1,
                        "medium": 2,
                        "low": 0,
                        "info": 1
                    },
                    "findings": [
                        {
                            "finding_id": "INT-001",
                            "finding_name": "Unquoted Service Path leading to Privilege Escalation",
                            "description": "A service was found running with an unquoted executable path containing spaces.",
                            "affected_endpoint": "WinServer-01 (10.0.10.5)",
                            "severity": "High",
                            "cvss_score": "7.8",
                            "cve_cwe": "CWE-428",
                            "remediation": "Enclose the service path in quotation marks in the registry.",
                            "references": "https://cwe.mitre.org/data/definitions/428.html"
                        },
                        {
                            "finding_id": "INT-002",
                            "finding_name": "SMB Signing Not Required",
                            "description": "SMB signing is disabled on the target server. An attacker could perform NTLM relay attacks.",
                            "affected_endpoint": "Multiple hosts (10.0.20.0/24)",
                            "severity": "Medium",
                            "cvss_score": "5.3",
                            "cve_cwe": "CWE-345",
                            "remediation": "Enforce SMB signing via Group Policy.",
                            "references": "https://docs.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/microsoft-network-server-digitally-sign-communications-always"
                        }
                    ]
                }
            ],
            "appendices": [
                {
                    "title": "Appendix A: Additional Data",
                    "content": "This is sample appendix content.",
                    "image": "image1.png"
                }
            ]
        }
    }

def generate_mock_chart(filename):
    source_img = "/app/image1.png"
    if os.path.exists(source_img):
        shutil.copy(source_img, f"/app/{filename}")
    else:
        # Create a dummy image if missing to prevent file not found
        with open(f"/app/{filename}", "wb") as f:
            f.write(b"")

if __name__ == "__main__":
    generate_mock_chart("mock_chart_internal.png")
