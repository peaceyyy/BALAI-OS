import os
import argparse
import sys

def sync_agent_directory(target=None):
    """
    Legacy entry point retained to prevent accidental user-global BALAI copies.

    BALAI is portable-first: every project receives its own .agent/ tree via
    boot_agent.py. This script deliberately performs no copy.
    """
    print("=" * 60)
    print("[RETIRED] USER-GLOBAL .AGENT SYNC")
    print("=" * 60)
    print("BALAI no longer copies .agent to user-global .agent or .copilot paths.")
    print("Bootstrap the target project instead:")
    print("  python boot_agent.py <path_to_project>")
    print("Existing global copies were not changed.")
    return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Retired: user-global .agent sync is no longer supported")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--root", action="store_true", help="Sync only to root .agent directory")
    group.add_argument("--copilot", action="store_true", help="Sync only to Copilot directory")
    
    args = parser.parse_args()
    
    target = None
    if args.root:
        target = "root"
    elif args.copilot:
        target = "copilot"
        
    run_success = sync_agent_directory(target)
    
    print("\n" + "=" * 60)
    if run_success:
        print("[DONE] Done.")
    else:
        print("[WARN]  Sync incomplete.")
    print("=" * 60)
