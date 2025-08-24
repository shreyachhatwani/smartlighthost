import os
import re
from typing import Dict, Any
from langchain_cerebras import ChatCerebras
from dotenv import load_dotenv

load_dotenv()

class EventClassificationAgent:
    """Agent responsible for classifying DDoS events based on severity"""
    
    def __init__(self, llm=None):
        self.llm = llm or ChatCerebras(
            api_key=os.getenv("CEREBRAS_API_KEY"),
            model="qwen-3-32b",
        )
        self.agent_id = "event_classification_agent"
        self.classification_levels = ["NORMAL", "SUSPICIOUS", "MODERATE", "SEVERE", "CRITICAL"]
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Classify the DDoS event based on available data"""
        alert = state.get("sensor_alert", "")
        metadata = state.get("threat_metadata", {})
        logs_summary = state.get("network_logs_summary", "")
        
        # Perform classification
        classification, confidence = self._classify_event(alert, metadata, logs_summary)
        
        # Update state
        state["classification"] = classification
        state["confidence_score"] = confidence
        state["messages"].append({
            "role": "assistant", 
            "content": f"DDoS event classified as {classification} with {confidence:.1%} confidence"
        })
        
        return state
    
    def _classify_event(self, alert: str, metadata: Dict, logs_summary: str) -> tuple:
        """Classify the DDoS threat level"""
        classification_prompt = f"""
        You are a DDoS attack detection expert. Classify this potential DDoS event:
        
        Alert: {alert}
        Network Analysis: {logs_summary}
        Total Packets: {metadata.get('total_packets', 0)}
        Unique Sources: {metadata.get('unique_sources', 0)}
        
        Classify the DDoS threat level as exactly one of:
        - NORMAL: Regular traffic, no DDoS indicators
        - SUSPICIOUS: Unusual patterns, possible reconnaissance 
        - MODERATE: DDoS attack detected, manageable impact
        - SEVERE: Large-scale DDoS, significant impact
        - CRITICAL: Massive DDoS attack, service disruption imminent
        
        Consider factors:
        - Traffic volume and rate
        - Source IP diversity 
        - Protocol distribution
        - Target concentration
        - Attack sophistication
        
        Provide confidence score (0.0-1.0) based on evidence strength.
        
        Format:
        Classification: [NORMAL/SUSPICIOUS/MODERATE/SEVERE/CRITICAL]
        Confidence: [0.0-1.0]
        Attack Type: [e.g., Volumetric, Protocol, Application Layer]
        Reasoning: [Brief technical explanation]
        """
        
        try:
            response = self.llm.invoke(classification_prompt)
            response_text = response.content.upper()
            
            # Extract classification
            classification = "MODERATE"  # Default
            confidence = 0.5
            
            for level in self.classification_levels:
                if level in response_text:
                    classification = level
                    # Set base confidence based on classification
                    confidence_map = {
                        "CRITICAL": 0.95,
                        "SEVERE": 0.90,
                        "MODERATE": 0.85,
                        "SUSPICIOUS": 0.75,
                        "NORMAL": 0.70
                    }
                    confidence = confidence_map.get(level, 0.5)
                    break
            
            # Try to extract confidence from response
            try:
                conf_match = re.search(r'confidence:\s*([0-9.]+)', response.content.lower())
                if conf_match:
                    confidence = float(conf_match.group(1))
            except:
                pass
                
        except Exception as e:
            classification = "MODERATE"  # Safe default for DDoS
            confidence = 0.5
        
        return classification, confidence
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["ddos_event_classification", "threat_severity_assessment", "confidence_scoring"],
            "input_requirements": ["sensor_alert", "threat_metadata", "network_logs_summary"],
            "output_provides": ["classification", "confidence_score"]
        }