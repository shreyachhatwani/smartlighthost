import os
from typing import Dict, Any
from langchain_cerebras import ChatCerebras
from dotenv import load_dotenv

load_dotenv()

class PlanningAgent:
    """Agent responsible for creating actionable DDoS mitigation plans"""
    
    def __init__(self, llm=None):
        self.llm = llm or ChatCerebras(
            api_key=os.getenv("CEREBRAS_API_KEY"),
            model="qwen-3-32b",
        )
        self.agent_id = "planning_agent"
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Create detailed DDoS mitigation execution plan"""
        classification = state.get("classification", "")
        ai_response = state.get("ai_response", "")
        metadata = state.get("threat_metadata", {})
        
        # Generate action plan
        action_plan = self._create_action_plan(classification, ai_response, metadata)
        
        # Update state
        state["action_plan"] = action_plan
        state["messages"].append({
            "role": "assistant",
            "content": "Created detailed DDoS mitigation execution plan"
        })
        
        return state
    
    def _create_action_plan(self, classification: str, ai_response: str, 
                          metadata: Dict) -> str:
        """Create executable DDoS mitigation plan"""
        
        planning_prompt = f"""
        Create an actionable DDoS mitigation plan based on this analysis:
        
        THREAT LEVEL: {classification}
        ANALYSIS: {ai_response}
        
        Create a step-by-step execution plan with:
        
        PHASE 1 - IMMEDIATE ACTIONS (0-5 minutes)
        - Specific technical steps to implement now
        - Commands to execute
        - Systems to activate
        
        PHASE 2 - SHORT TERM RESPONSE (5-30 minutes)  
        - Mitigation scaling procedures
        - Stakeholder notifications
        - Evidence collection tasks
        
        PHASE 3 - SUSTAINED DEFENSE (30+ minutes)
        - Long-term monitoring setup
        - Capacity planning adjustments
        - Post-incident preparation
        
        ROLLBACK PLAN
        - Steps to reverse actions if needed
        - Criteria for plan modification
        
        Include specific commands, timeframes, and responsible parties.
        Make each step clear and executable by technical staff.
        """
        
        try:
            response = self.llm.invoke(planning_prompt)
            return response.content
        except Exception as e:
            return self._get_fallback_plan(classification)
    
    def _get_fallback_plan(self, classification: str) -> str:
        """Provide fallback plan if LLM fails"""
        return f"""Emergency DDoS Mitigation Plan - {classification} Level

PHASE 1 - IMMEDIATE ACTIONS (0-5 minutes)
1. Enable rate limiting on all edge devices
2. Activate DDoS protection services
3. Contact ISP for upstream filtering
4. Alert incident response team

PHASE 2 - SHORT TERM RESPONSE (5-30 minutes)
1. Analyze attack patterns and adjust filters
2. Scale infrastructure if needed
3. Notify stakeholders
4. Begin evidence collection

PHASE 3 - SUSTAINED DEFENSE (30+ minutes)
1. Monitor attack evolution
2. Implement long-term filtering rules
3. Document incident timeline
4. Prepare post-incident report

ROLLBACK PLAN
- Remove filters if false positive
- Restore normal traffic flow
- Document lessons learned"""
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["mitigation_planning", "action_plan_creation", "phased_response_design"],
            "input_requirements": ["classification", "ai_response", "threat_metadata"],
            "output_provides": ["action_plan"]
        }