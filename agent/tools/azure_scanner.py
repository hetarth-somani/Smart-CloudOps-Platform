from typing import List, Dict, Any

def scan_azure_vms() -> List[Dict[str, Any]]:
    """Scan Azure VMs for underutilization."""
    return [{
        "resource": "vm-finance-analytics",
        "provider": "Azure",
        "resource_type": "Virtual Machine",
        "finding": "VM Standard_D4s_v3 has CPU < 10% over 30 days.",
        "evidence": {"avg_cpu_percent": 8.5, "days_measured": 30},
        "proposed_action": "resize_azure_vm",
        "monthly_saving": 65.00,
        "tags": {"environment": "non-prod"}
    }]

def scan_azure_disks() -> List[Dict[str, Any]]:
    """Identify unattached managed disks in Azure."""
    return [{
        "resource": "disk-unattached-1",
        "provider": "Azure",
        "resource_type": "Managed Disk",
        "finding": "Disk is unattached for > 15 days.",
        "evidence": {"unattached_days": 18},
        "proposed_action": "delete_disk",
        "monthly_saving": 40.00,
        "tags": {}
    }]

def run_azure_scan() -> List[Dict[str, Any]]:
    """Aggregates all Azure findings."""
    all_findings = scan_azure_vms() + scan_azure_disks()
    filtered_findings = []
    
    for f in all_findings:
        tags = f.get("tags", {})
        tag_vals = [str(v).lower() for v in tags.values()]
        if any(tag in tag_vals for tag in ["do-not-optimize", "protected", "critical"]):
            continue
        filtered_findings.append(f)
        
    return filtered_findings
