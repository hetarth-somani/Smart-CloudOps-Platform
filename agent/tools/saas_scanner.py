from typing import List, Dict, Any

def scan_datadog() -> List[Dict[str, Any]]:
    """Scan Datadog for unused seats."""
    return [{
        "resource": "datadog-user-jdoe@example.com",
        "provider": "SaaS",
        "resource_type": "Datadog Seat",
        "finding": "User has not logged in for 90 days.",
        "evidence": {"last_login_days_ago": 92},
        "proposed_action": "revoke_datadog_seat",
        "monthly_saving": 15.00,
        "tags": {}
    }]

def scan_slack_github() -> List[Dict[str, Any]]:
    """Scan GitHub and Slack for unused licenses."""
    return [{
        "resource": "github-copilot-mscott",
        "provider": "SaaS",
        "resource_type": "GitHub Copilot License",
        "finding": "Copilot seat assigned but 0 lines accepted in 30 days.",
        "evidence": {"lines_accepted_30d": 0},
        "proposed_action": "revoke_github_copilot",
        "monthly_saving": 19.00,
        "tags": {"department": "sales"}
    }]

def run_saas_scan() -> List[Dict[str, Any]]:
    """Aggregates SaaS license findings based on §7.3 specifications."""
    return scan_datadog() + scan_slack_github()
