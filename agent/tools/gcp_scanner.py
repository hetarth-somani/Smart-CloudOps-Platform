from typing import List, Dict, Any

def scan_gcp_compute() -> List[Dict[str, Any]]:
    """Scan GCP Compute Engine for idle instances."""
    return [{
        "resource": "gce-marketing-node-1",
        "provider": "GCP",
        "resource_type": "Compute Engine",
        "finding": "GCE n1-standard-4 has CPU < 10% over 30 days.",
        "evidence": {"avg_cpu_percent": 9.2, "days_measured": 30},
        "proposed_action": "resize_gce_instance",
        "monthly_saving": 54.00,
        "tags": {"environment": "sandbox"}
    }]

def run_gcp_scan() -> List[Dict[str, Any]]:
    """Aggregates all GCP findings and applies global exclusion tags."""
    all_findings = scan_gcp_compute()
    return [
        f for f in all_findings 
        if "protected" not in [str(v).lower() for v in f.get("tags", {}).values()]
    ]
