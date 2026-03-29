from typing import List, Dict, Any

def scan_ec2_instances() -> List[Dict[str, Any]]:
    """Scan EC2 instances to find underutilized ones (e.g. CPU < 10%)."""
    # Mocking EC2 scanner
    return [{
        "resource": "i-0abcd1234efgh5678",
        "provider": "AWS",
        "resource_type": "EC2",
        "finding": "EC2 instance m5.large has average CPU < 5% over 30 days.",
        "evidence": {"avg_cpu_percent": 3.2, "days_measured": 30},
        "proposed_action": "resize_ec2",
        "monthly_saving": 45.00,
        "tags": {"environment": "dev", "team": "data"}
    }]

def scan_rds_instances() -> List[Dict[str, Any]]:
    """Scan RDS instances for idle databases."""
    # Mocking RDS scanner
    return [{
        "resource": "db-abc123xyz",
        "provider": "AWS",
        "resource_type": "RDS",
        "finding": "RDS db.t3.large has 0 connections in the last 14 days.",
        "evidence": {"connections": 0, "days_measured": 14},
        "proposed_action": "snapshot_and_terminate_rds",
        "monthly_saving": 120.00,
        "tags": {"environment": "staging"}
    }]

def run_aws_scan() -> List[Dict[str, Any]]:
    """Runs all AWS scanners and aggregates findings."""
    all_findings = scan_ec2_instances() + scan_rds_instances()
    
    filtered_findings = []
    
    for f in all_findings:
        tags = f.get("tags", {})
        tag_vals = [str(v).lower() for v in tags.values()]
        
        # Rule check: Never touch do-not-optimize or protected or critical
        if any(tag in tag_vals for tag in ["do-not-optimize", "protected", "critical"]):
            continue
            
        filtered_findings.append(f)
        
    return filtered_findings
