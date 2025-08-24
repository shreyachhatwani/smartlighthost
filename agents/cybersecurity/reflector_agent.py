import os
from typing import Dict, Any
from langchain_cerebras import ChatCerebras
from dotenv import load_dotenv

load_dotenv()

class ReflectorAgent:
    """Agent responsible for reviewing and validating DDoS mitigation plans"""
    
    def __init__(self, llm=None):
        self.llm = llm or ChatCerebras(
            api_key=os.getenv("CEREBRAS_API_KEY"),
            model="qwen-3-32b",
        )
        self.agent_id = "reflector_agent"
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Review and validate the DDoS mitigation plan"""
        action_plan = state.get("action_plan", "")
        classification = state.get("classification", "")
        confidence = state.get("confidence_score", 0.5)
        
        # Review the plan
        plan_review, plan_approved = self._review_plan(action_plan, classification, confidence)
        
        # Update state
        state["plan_review"] = plan_review
        state["plan_approved"] = plan_approved
        state["messages"].append({
            "role": "assistant",
            "content": f"Plan review completed: {'APPROVED' if plan_approved else 'NEEDS REVISION'}"
        })
        
        return state
    
    def _review_plan(self, action_plan: str, classification: str, 
                    confidence: float) -> tuple:
        """Review the mitigation plan for completeness and effectiveness"""
        
        reflection_prompt = f"""
        Review this DDoS mitigation plan for completeness and effectiveness:
        
        PLAN TO REVIEW:
        {action_plan}
        
        CONTEXT:
        - Threat Level: {classification}
        - Confidence: {confidence:.1%}
        
        Evaluate the plan across these criteria:
        
        1. TECHNICAL SOUNDNESS
           - Are mitigation steps appropriate for threat level?
           - Are commands and procedures technically correct?
           - Is the timeline realistic?
        
        2. COMPLETENESS
           - Are all critical response phases covered?
           - Is stakeholder communication adequate?
           - Are rollback procedures included?
        
        3. RISK ASSESSMENT
           - Could any steps cause service disruption?
           - Are there missing safety checks?
           - Is escalation path clear?
        
        4. EXECUTABILITY  
           - Are steps clear and actionable?
           - Are responsibilities well-defined?
           - Are prerequisites identified?
        
        Provide your assessment as:
        APPROVED: Plan is ready for execution
        NEEDS_REVISION: Plan requires modifications
        
        If NEEDS_REVISION, specify exactly what needs to be changed.
        """
        
        try:
            response = self.llm.invoke(reflection_prompt)
            plan_review = response.content
            
            # Determine if plan is approved
            review_upper = plan_review.upper()
            plan_approved = "APPROVED" in review_upper and "NEEDS_REVISION" not in review_upper
            
            # Additional validation rules
            if classification in ["CRITICAL", "SEVERE"] and confidence < 0.8:
                plan_approved = False
                plan_review += "\n\nNote: High-severity plans require higher confidence for approval."
            
        except Exception as e:
            plan_review = f"Error reviewing plan: {str(e)}"
            plan_approved = False
        
        return plan_review, plan_approved
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["plan_validation", "risk_assessment", "quality_assurance"],
            "input_requirements": ["action_plan", "classification", "confidence_score"],
            "output_provides": ["plan_review", "plan_approved"]
        }