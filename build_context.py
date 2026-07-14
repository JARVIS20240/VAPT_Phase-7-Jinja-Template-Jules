import json
import shutil
import os

def get_sample_context():
    return {
        "report": {
            "metadata": {
                "title": "Security Assessment Findings Report",
                "start_date": "March 1st, 2026",
                "end_date": "March 15th, 2026",
                "testing_duration": "14 Days",
                "version": "1.0",
                "project_code": "DC-001",
                "date_issued": "March 18th, 2026"
            },
            "company": {
                "name": "Cybersecurity Umbrella",
                "contact_name": "Nilesh Tank",
                "contact_title": "Lead Penetration Tester",
                "contact_email": "nilesh@cybersecurityumbrella.com"
            },
            "client": {
                "name": "DEMO CORP",
                "contact_name": "Jane Doe",
                "contact_title": "CISO",
                "contact_email": "jane.doe@democorp.com"
            },
            "generated_assets": {
                "company_logo": "Report_Templates_Resources/CSU_Logo.jpg",
                "lifecycle_image": "image.png"
            },
            "penetration_tests": [
                {
                    "type": "Internal Network PT",
                    "scope": {
                        "target_scope": "Internal corporate network, employee subnets, server VLANs.",
                        "network_range": "10.0.0.0/8",
                        "exclusions": [
                            "Production database cluster (10.0.50.x)",
                            "Mainframe system"
                        ],
                        "allowances": [
                            "Testing allowed during business hours",
                            "Active directory enumeration permitted"
                        ]
                    },
                    "executive_summary": {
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
                        "observations": [
                            "Insufficient network segmentation between user and server VLANs.",
                            "Lack of multi-factor authentication for internal administrative services."
                        ],
                        "business_risk_summary": "Successful exploitation could lead to unauthorized access, domain compromise, and potential exfiltration of sensitive employee data."
                    },
                    "severity_counts": {
                        "critical": 1,
                        "high": 1,
                        "medium": 2,
                        "low": 0,
                        "informational": 1,
                        "total": 5
                    },
                    "severity_chart": "mock_chart_internal.png",
                    "findings": [
                        {
                            "id": "INT-001",
                            "title": "Unquoted Service Path leading to Privilege Escalation",
                            "severity": "High",
                            "status": "Open",
                            "cvss_score": 7.8,
                            "cvss_vector": "CVSS:3.1/AV:L/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:H",
                            "risk": "High",
                            "description": "A service was found running with an unquoted executable path containing spaces. A local attacker can drop a malicious executable in the path to escalate privileges to SYSTEM.",
                            "impact": "An attacker with low privileges could gain full control of the affected host.",
                            "endpoint": "WinServer-01 (10.0.10.5)",
                            "affected_assets": "WinServer-01",
                            "cve": "",
                            "cwe": "CWE-428",
                            "references": [
                                "https://cwe.mitre.org/data/definitions/428.html"
                            ],
                            "remediation": "Enclose the service path in quotation marks in the registry.",
                            "proof_images": [
                                {
                                    "image": "Report_Templates_Resources/CSU_Logo.jpg",
                                    "caption": "Screenshot demonstrating unquoted service path."
                                }
                            ],
                            "severity_color": "FF0000",
                            "status_color": "C00000"
                        },
                        {
                            "id": "INT-002",
                            "title": "SMB Signing Not Required",
                            "severity": "Medium",
                            "status": "Mitigated",
                            "cvss_score": 5.3,
                            "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:L/A:N",
                            "risk": "Medium",
                            "description": "SMB signing is disabled on the target server. An attacker could perform NTLM relay attacks.",
                            "impact": "Potential unauthorized access to other systems in the domain via relayed credentials.",
                            "endpoint": "Multiple hosts (10.0.20.0/24)",
                            "affected_assets": "Multiple hosts",
                            "cve": "",
                            "cwe": "CWE-345",
                            "references": [
                                "https://docs.microsoft.com/en-us/windows/security/threat-protection/security-policy-settings/microsoft-network-server-digitally-sign-communications-always"
                            ],
                            "remediation": "Enforce SMB signing via Group Policy.",
                            "proof_images": [],
                            "severity_color": "FFC000",
                            "status_color": "00AE50"
                        }
                    ]
                }
            ],
            "appendices": []
        }
    }

def generate_mock_chart(filename):
    source_img = "/app/image.png"
    if os.path.exists(source_img):
        shutil.copy(source_img, f"/app/{filename}")
    else:
        # Create a dummy image if missing to prevent file not found
        with open(f"/app/{filename}", "wb") as f:
            f.write(b"")

if __name__ == "__main__":
    generate_mock_chart("mock_chart_internal.png")
