# from manager_agent import create_ddos_manager
from agents.cybersecurity.manager_agent import create_ddos_manager


class CybersecurityAgentExecutor:
    """Uses your Cybersecurity ManagerAgent (LangGraph pipeline) to process threats."""

    def __init__(self):
        # Initializes your ManagerAgent from the code you provided
        self.manager = create_ddos_manager()

    async def execute(self, task: str):
        # Runs the full pipeline synchronously (safe to call inside async)
        result = self.manager.process_threat(task)

        # Return a clean summary for the Host Agent
        return {
            "classification": result.get("classification", "N/A"),
            "final_action": result.get("final_action", "N/A"),
            "confidence_score": result.get("confidence_score", 0.0),
        }
