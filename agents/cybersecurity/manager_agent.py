import os
import datetime
from typing import Dict, List, Any, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from dotenv import load_dotenv

# Import all agents
# from data_ingestion_agent import DataIngestionAgent
# from event_classification_agent import EventClassificationAgent
# from rag_retrieval_agent import RAGRetrievalAgent
# from reasoning_agent import ReasoningAgent
# from planning_agent import PlanningAgent
# from reflector_agent import ReflectorAgent
# from human_in_loop_agent import HumanInLoopAgent
# from agents.cybersecurity.agent_executor import CybersecurityAgentExecutor

#CHANGED
try:
    # Absolute imports (when running from project root)
    from agents.cybersecurity.data_ingestion_agent import DataIngestionAgent
    from agents.cybersecurity.event_classification_agent import EventClassificationAgent
    from agents.cybersecurity.rag_retrieval_agent import RAGRetrievalAgent
    from agents.cybersecurity.reasoning_agent import ReasoningAgent
    from agents.cybersecurity.planning_agent import PlanningAgent
    from agents.cybersecurity.reflector_agent import ReflectorAgent
    from agents.cybersecurity.human_in_loop_agent import HumanInLoopAgent
    
except ImportError:
    # Relative imports (when running from inside folder)
    from .data_ingestion_agent import DataIngestionAgent
    from .event_classification_agent import EventClassificationAgent
    from .rag_retrieval_agent import RAGRetrievalAgent
    from .reasoning_agent import ReasoningAgent
    from .planning_agent import PlanningAgent
    from .reflector_agent import ReflectorAgent
    from .human_in_loop_agent import HumanInLoopAgent
    



load_dotenv()

class DDoSDetectionState(TypedDict):
    """State object that gets passed between agents"""
    sensor_alert: str
    messages: Annotated[list, add_messages]
    classification: str
    threat_metadata: Dict[str, Any]
    retrieved_docs: List[Dict]
    ai_response: str
    action_plan: str
    plan_review: str
    plan_approved: bool
    human_decision: str
    final_action: str
    timestamp: str
    confidence_score: float
    network_logs_summary: str

class ManagerAgent:
    """Manager agent that orchestrates all other agents in the DDoS detection system"""
    
    def __init__(self):
        self.agent_id = "manager_agent"
        
        # Initialize all agents
        self.agents = {
            "data_ingestion": DataIngestionAgent(),
            "event_classification": EventClassificationAgent(),
            "rag_retrieval": RAGRetrievalAgent(),
            "reasoning": ReasoningAgent(),
            "planning": PlanningAgent(),
            "reflector": ReflectorAgent(),
            "human_in_loop": HumanInLoopAgent()
        }
        
        # Create the workflow graph
        self.workflow = self._create_workflow()
        self.app = self.workflow.compile()
        
        # Agent registry for A2A protocol
        self.agent_registry = self._build_agent_registry()
    
    def _build_agent_registry(self) -> Dict[str, Dict]:
        """Build registry of agent capabilities for A2A protocol"""
        registry = {}
        for agent_name, agent in self.agents.items():
            if hasattr(agent, 'get_capabilities'):
                registry[agent_name] = agent.get_capabilities()
        return registry
    
    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow for agent orchestration"""
        workflow = StateGraph(DDoSDetectionState)
        
        # Add nodes for each agent
        workflow.add_node("data_ingestion", self._run_data_ingestion)
        workflow.add_node("classify_event", self._run_classification)
        workflow.add_node("retrieve_intel", self._run_retrieval)
        workflow.add_node("reasoning", self._run_reasoning)
        workflow.add_node("planning", self._run_planning)
        workflow.add_node("plan_reflector", self._run_reflector)
        workflow.add_node("human_review", self._run_human_review)
        
        # Define workflow edges
        workflow.set_entry_point("data_ingestion")
        workflow.add_edge("data_ingestion", "classify_event")
        workflow.add_edge("classify_event", "retrieve_intel")
        workflow.add_edge("retrieve_intel", "reasoning")
        workflow.add_edge("reasoning", "planning")
        workflow.add_edge("planning", "plan_reflector")
        
        # Conditional edges
        workflow.add_conditional_edges(
            "plan_reflector", 
            self._plan_decision, 
            {"human_review": "human_review", "planning": "planning"}
        )
        # workflow.add_conditional_edge(
        #     "human_review", 
        #     self._human_decision_router, 
        #     {"approved": END, "not_approved": "planning"}
        # )
        #changed
        workflow.add_conditional_edges(
            "human_review", 
            self._human_decision_router, 
            {"approved": END, "not_approved": "planning"}
        )
        
        return workflow
    
    def _run_data_ingestion(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute data ingestion agent"""
        return self.agents["data_ingestion"].process(state)
    
    def _run_classification(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute event classification agent"""
        return self.agents["event_classification"].process(state)
    
    def _run_retrieval(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute RAG retrieval agent"""
        return self.agents["rag_retrieval"].process(state)
    
    def _run_reasoning(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute reasoning agent"""
        return self.agents["reasoning"].process(state)
    
    def _run_planning(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute planning agent"""
        return self.agents["planning"].process(state)
    
    def _run_reflector(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute reflector agent"""
        return self.agents["reflector"].process(state)
    
    def _run_human_review(self, state: DDoSDetectionState) -> DDoSDetectionState:
        """Execute human-in-loop agent"""
        return self.agents["human_in_loop"].process(state)
    
    def _plan_decision(self, state: DDoSDetectionState) -> str:
        """Decision function for plan reflector"""
        return "human_review" if state["plan_approved"] else "planning"
    
    def _human_decision_router(self, state: DDoSDetectionState) -> str:
        """Decision function for human review"""
        decision = state.get("human_decision", "PENDING")
        return "approved" if decision in ["EXECUTE", "MODIFY_AND_EXECUTE"] else "not_approved"
    
    def process_threat(self, sensor_alert: str, human_decision: str = "PENDING") -> Dict[str, Any]:
        """Process a DDoS threat through the complete agent pipeline"""
        
        # Initialize state
        initial_state = DDoSDetectionState(
            sensor_alert=sensor_alert,
            messages=[],
            classification="",
            threat_metadata={},
            retrieved_docs=[],
            ai_response="",
            action_plan="",
            plan_review="",
            plan_approved=False,
            human_decision=human_decision,
            final_action="",
            timestamp="",
            confidence_score=0.0,
            network_logs_summary=""
        )
        
        try:
            # Execute the workflow
            result = self.app.invoke(initial_state)
            
            # Add execution metadata
            result["execution_metadata"] = {
                "manager_id": self.agent_id,
                "agents_used": list(self.agents.keys()),
                "execution_time": datetime.datetime.now().isoformat(),
                "workflow_status": "SUCCESS"
            }
            
            return result
            
        except Exception as e:
            return {
                "error": f"DDoS detection pipeline failed: {str(e)}",
                "sensor_alert": sensor_alert,
                "classification": "ERROR",
                "final_action": "SYSTEM_ERROR",
                "action_plan": f"System error occurred: {str(e)}",
                "confidence_score": 0.0,
                "timestamp": datetime.datetime.now().isoformat(),
                "execution_metadata": {
                    "manager_id": self.agent_id,
                    "workflow_status": "FAILED",
                    "error": str(e)
                }
            }
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all managed agents"""
        status = {
            "manager_id": self.agent_id,
            "timestamp": datetime.datetime.now().isoformat(),
            "agents": {}
        }
        
        for agent_name, agent in self.agents.items():
            status["agents"][agent_name] = {
                "agent_id": agent.agent_id,
                "status": "ACTIVE",
                "capabilities": agent.get_capabilities() if hasattr(agent, 'get_capabilities') else {}
            }
        
        return status
    
    def get_workflow_visualization(self) -> str:
        """Get a text representation of the workflow"""
        return """
        DDoS Detection Workflow:
        
        1. Data Ingestion Agent
           ↓
        2. Event Classification Agent
           ↓
        3. RAG Retrieval Agent
           ↓
        4. Reasoning Agent
           ↓
        5. Planning Agent
           ↓
        6. Reflector Agent
           ↓
        7. Human-in-Loop Agent (if needed)
           ↓
        Final Action Execution
        """
    
    def enable_a2a_protocol(self, protocol_config: Dict[str, Any]) -> bool:
        """Enable A2A protocol for inter-agent communication"""
        # This method would implement A2A protocol setup
        # For now, it's a placeholder for future implementation
        print(f"A2A Protocol configuration received: {protocol_config}")
        return True

# Convenience function to create the manager
def create_ddos_manager():
    """Create and initialize the DDoS detection system manager"""
    required_env_vars = ["CEREBRAS_API_KEY", "PINECONE_API_KEY"]
    
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Warning: Missing environment variables: {missing_vars}")
        print("System will run with limited functionality.")
    
    return ManagerAgent()

# Example usage
if __name__ == "__main__":
    # Create the manager
    manager = create_ddos_manager()
    
    # Get system status
    status = manager.get_agent_status()
    print("System Status:")
    print(f"Manager ID: {status['manager_id']}")
    print(f"Active Agents: {len(status['agents'])}")
    
    # Show workflow
    print("\n" + manager.get_workflow_visualization())
    
    # Test with a sample threat
    test_alert = "High volume TCP flood detected from multiple sources targeting web server"
    
    print(f"\nProcessing threat: {test_alert}")
    result = manager.process_threat(test_alert)
    
    print(f"\nClassification: {result.get('classification', 'N/A')}")
    print(f"Confidence: {result.get('confidence_score', 0):.1%}")
    print(f"Final Action: {result.get('final_action', 'N/A')}")
    
    # Test with human decision
    print("\n\nTesting with human approval...")
    result_with_human = manager.process_threat(test_alert, human_decision="EXECUTE")
    print(f"Final Action: {result_with_human.get('final_action', 'N/A')}")