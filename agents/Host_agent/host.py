import datetime
import sys
import os

# Add parent directory to sys.path so Python can resolve the cybersecurity package
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import the DDoS manager from cybersecurity manager_agent.py
from cybersecurity.manager_agent import create_ddos_manager

class HostAgent:
    """Host agent that connects first to the Cybersecurity Manager Agent"""

    def __init__(self):
        self.agent_id = "host_agent"
        # Initialize Cybersecurity Manager Agent
        self.manager_agent = create_ddos_manager()

    def send_to_cybersec(self, alert: str, human_decision: str = "PENDING"):
        """Send security alerts to the Cybersecurity Manager Agent"""
        print(f"[HostAgent → ManagerAgent] Sending alert: {alert}")
        return self.manager_agent.process_threat(alert, human_decision)

    def get_status(self):
        """Return basic host status"""
        return {
            "host_id": self.agent_id,
            "timestamp": datetime.datetime.now().isoformat(),
            "connected_to": "cybersecurity.manager_agent"
        }


if __name__ == "__main__":
    host = HostAgent()

    # 1. Print host status
    print("Host Status:", host.get_status())

    # 2. Send a sample cybersecurity alert
    test_alert = "High volume TCP flood detected from multiple IPs targeting web server"
    result = host.send_to_cybersec(test_alert)

    print("\n[Pipeline Result]")
    print(f"Classification: {result.get('classification', 'N/A')}")
    print(f"Confidence: {result.get('confidence_score', 0):.1%}")
    print(f"Final Action: {result.get('final_action', 'N/A')}")

    # 3. Example with human decision included
    result_with_human = host.send_to_cybersec(test_alert, human_decision="EXECUTE")
    print("\n[Pipeline Result With Human Decision]")
    print(f"Final Action: {result_with_human.get('final_action', 'N/A')}")
