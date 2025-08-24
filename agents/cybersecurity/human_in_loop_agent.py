import os
from typing import Dict, Any
from enum import Enum

class HumanDecision(Enum):
    """Enum for human decision types"""
    EXECUTE = "EXECUTE"
    MODIFY_AND_EXECUTE = "MODIFY_AND_EXECUTE"
    REJECT = "REJECT"
    PENDING = "PENDING"

class HumanInLoopAgent:
    """Agent responsible for human interaction and decision processing"""
    
    def __init__(self):
        self.agent_id = "human_in_loop_agent"
        self.decision_types = HumanDecision
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process human decision and update system state"""
        classification = state.get("classification", "")
        action_plan = state.get("action_plan", "")
        plan_review = state.get("plan_review", "")
        human_decision = state.get("human_decision", "PENDING")
        
        # Process the human decision
        final_action, status_message = self._process_decision(
            human_decision, classification, action_plan, plan_review
        )
        
        # Update state
        state["final_action"] = final_action
        state["messages"].append({
            "role": "system",
            "content": status_message
        })
        
        return state
    
    def _process_decision(self, human_decision: str, classification: str, 
                         action_plan: str, plan_review: str) -> tuple:
        """Process human decision and generate appropriate response"""
        
        if human_decision == HumanDecision.EXECUTE.value:
            final_action = "PLAN_EXECUTION_INITIATED"
            status_message = f"""
🚀 EXECUTING DDOS MITIGATION PLAN

Classification: {classification}
Plan Status: APPROVED FOR EXECUTION
Action: Implementing all mitigation steps immediately

✅ Automatic DDoS defenses activated
✅ Upstream filtering requests sent  
✅ Incident response team notified
✅ Monitoring systems engaged

The DDoS mitigation plan is now being executed automatically.
All technical teams have been notified and are responding.
            """
            
        elif human_decision == HumanDecision.MODIFY_AND_EXECUTE.value:
            final_action = "PLAN_MODIFICATION_REQUESTED"
            status_message = f"""
🔧 MODIFYING AND EXECUTING DDOS PLAN

Classification: {classification}
Plan Status: APPROVED WITH MODIFICATIONS
Action: Incorporating human feedback and executing

✅ Plan modifications being implemented
✅ Custom mitigation steps added
✅ Enhanced monitoring configured
✅ Modified plan ready for deployment

The DDoS mitigation plan has been customized based on human input 
and is now being deployed with the requested modifications.
            """
            
        elif human_decision == HumanDecision.REJECT.value:
            final_action = "PLAN_REJECTED_MANUAL_OVERRIDE"
            status_message = f"""
❌ DDOS PLAN REJECTED - MANUAL OVERRIDE

Classification: {classification}
Plan Status: REJECTED BY HUMAN OPERATOR
Action: Awaiting manual intervention

⚠️ Automated response disabled
⚠️ Manual mitigation required
⚠️ Human operator taking control
⚠️ Incident escalated to senior team

The automated DDoS response has been overridden.
Human operators are now handling the incident manually.
            """
            
        else:
            final_action = "AWAITING_HUMAN_DECISION"
            status_message = f"""
⏳ AWAITING HUMAN DECISION

Classification: {classification}
Plan Status: READY FOR REVIEW
Action: Pending human operator input

Plan Options:
1. EXECUTE - Deploy the mitigation plan immediately
2. MODIFY_AND_EXECUTE - Customize plan then deploy  
3. REJECT - Override automated response

The DDoS mitigation plan is ready and awaiting your decision.
Please review the plan details and select your preferred action.
            """
        
        return final_action, status_message
    
    def request_human_input(self, state: Dict[str, Any]) -> Dict[str, str]:
        """Generate human decision request based on current state"""
        classification = state.get("classification", "")
        confidence = state.get("confidence_score", 0.0)
        plan_approved = state.get("plan_approved", False)
        
        return {
            "request_type": "HUMAN_DECISION_REQUIRED",
            "classification": classification,
            "confidence": confidence,
            "plan_status": "APPROVED" if plan_approved else "NEEDS_REVIEW",
            "options": [d.value for d in HumanDecision if d != HumanDecision.PENDING],
            "recommended_action": self._get_recommendation(classification, confidence, plan_approved)
        }
    
    def _get_recommendation(self, classification: str, confidence: float, 
                          plan_approved: bool) -> str:
        """Generate recommendation based on system state"""
        if classification in ["CRITICAL", "SEVERE"] and confidence > 0.9 and plan_approved:
            return HumanDecision.EXECUTE.value
        elif classification in ["MODERATE"] and plan_approved:
            return HumanDecision.MODIFY_AND_EXECUTE.value
        else:
            return HumanDecision.PENDING.value
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["human_interaction", "decision_processing", "manual_override"],
            "input_requirements": ["classification", "action_plan", "plan_review", "human_decision"],
            "output_provides": ["final_action", "human_feedback"]
        }