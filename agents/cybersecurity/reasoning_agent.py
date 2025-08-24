import os
from typing import Dict, Any
from langchain_cerebras import ChatCerebras
from dotenv import load_dotenv

load_dotenv()

class ReasoningAgent:
    """Agent responsible for analyzing DDoS attacks and generating response strategies"""
    
    def __init__(self, llm=None):
        self.llm = llm or ChatCerebras(
            api_key=os.getenv("CEREBRAS_API_KEY"),
            model="qwen-3-32b",
        )
        self.agent_id = "reasoning_agent"
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze DDoS attack and generate comprehensive response strategy"""
        alert = state.get("sensor_alert", "")
        classification = state.get("classification", "")
        docs = state.get("retrieved_docs", [])
        metadata = state.get("threat_metadata", {})
        
        # Generate response strategy
        ai_response = self._generate_response_strategy(alert, classification, docs, metadata)
        
        # Update state
        state["ai_response"] = ai_response
        state["messages"].append({
            "role": "assistant",
            "content": "Generated comprehensive DDoS attack analysis and response strategy"
        })
        
        return state
    
    def _generate_response_strategy(self, alert: str, classification: str, 
                                   docs: list, metadata: Dict) -> str:
        """Generate DDoS response strategy based on analysis"""
        
        # Prepare document context
        doc_context = "\n\n".join([
            f"Knowledge Source {i+1}:\n{doc['content']}" 
            for i, doc in enumerate(docs) if doc.get('relevance_score', 0) > 0.6
        ])
        
        reasoning_prompt = f"""
        You are a DDoS incident response specialist. Analyze this attack and generate response strategy.
        
        ATTACK DETAILS:
        - Alert: {alert}
        - Classification: {classification}
        - Total Packets: {metadata.get('total_packets', 'Unknown')}
        - Unique Sources: {metadata.get('unique_sources', 'Unknown')}
        - Timestamp: {metadata.get('timestamp', 'Unknown')}
        
        KNOWLEDGE BASE:
        {doc_context}
        
        Generate comprehensive DDoS response analysis covering:
        
        1. ATTACK ASSESSMENT
           - Attack type and vectors identified
           - Scale and potential impact
           - Source analysis (botnet, single source, etc.)
           
        2. IMMEDIATE TECHNICAL RESPONSE
           - Traffic filtering and rate limiting
           - Upstream mitigation requests
           - System resource protection
           
        3. STAKEHOLDER COMMUNICATION
           - Internal teams to notify
           - External parties (ISP, CDN, law enforcement)
           - Customer/user communication plan
           
        4. MONITORING AND DOCUMENTATION
           - Key metrics to track
           - Evidence collection procedures
           - Attack timeline documentation
        
        Base recommendations on the {classification} severity level.
        Be specific and actionable for cybersecurity teams.
        """
        
        try:
            response = self.llm.invoke(reasoning_prompt)
            return response.content
        except Exception as e:
            return f"Error generating DDoS response: {str(e)}\n\nFallback: Implement immediate DDoS mitigation for {classification} level attack: {alert}"
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["attack_analysis", "response_strategy_generation", "incident_assessment"],
            "input_requirements": ["sensor_alert", "classification", "retrieved_docs", "threat_metadata"],
            "output_provides": ["ai_response"]
        }