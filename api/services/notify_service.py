import os
from typing import Dict, Any

def send_slack_approval_card(finding: Dict[str, Any], approval_token: str):
    """
    Sends a Block Kit message to Slack with Approve/Reject buttons containing the JWT token.
    Follows §6.2 Slack approval channel specification.
    """
    app_base_url = os.environ.get("APP_BASE_URL", "http://localhost:5173")
    
    # Mock sending to a slack channel
    print(f"Sending Slack Block Kit notification for finding {finding.get('id')}...")
    
    blocks = [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"🚨 *Optimization Opportunity:* {finding.get('finding')}\n*Monthly Savings:* ${finding.get('monthly_saving')}"
            }
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Approve"},
                    "style": "primary",
                    "url": f"{app_base_url}/api/approvals/approve?token={approval_token}"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Reject"},
                    "style": "danger",
                    "url": f"{app_base_url}/reject?token={approval_token}"
                }
            ]
        }
    ]
    
    return blocks
