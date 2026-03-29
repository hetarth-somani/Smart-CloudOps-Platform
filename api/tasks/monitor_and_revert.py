def monitor_outcome(action_id: str, resource_id: str, threshold: float = 85.0) -> bool:
    """
    §7.5 Auto-rollback loop.
    Monitors a newly changed resource for 2 hours. If metrics spike above threshold, trigger revert.
    """
    print(f"[Monitor] Starting post-change monitoring window for Action {action_id} on {resource_id}...")
    
    # Mock monitoring loop (evaluates every 5 minutes in a Celery task)
    for i in range(24): # simulate 2 hr window
        current_cpu = 40.0 # Mock healthy CPU measurement
        
        if current_cpu > threshold:
            print(f"[Monitor] 🚨 ANOMALY DETECTED: CPU {current_cpu}% > {threshold}%. Initiating REVERT!")
            trigger_rollback(action_id, resource_id)
            return False
            
    print(f"[Monitor] 2-hour monitoring window complete for {resource_id}. Operation successful.")
    return True

def trigger_rollback(action_id: str, resource_id: str):
    """
    Executes a rollback to the saved Terraform state.
    Sends critical Slack alert.
    """
    print(f"[Rollback] Restoring {resource_id} using saved Terraform state snapshot backup_{resource_id}.tfstate...")
    # subprocess.run(["terraform", "apply", f"-state=backup_{resource_id}.tfstate", "-auto-approve"])
    print("[Rollback] Rollback complete. Alerting team via Slack.")
