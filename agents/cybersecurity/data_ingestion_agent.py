import os
import json
import datetime
from typing import Dict, List, Any
from kafka import KafkaConsumer
from langchain_cerebras import ChatCerebras
from dotenv import load_dotenv
import re

load_dotenv()

class DataIngestionAgent:
    """Agent responsible for ingesting and analyzing network logs from Kafka"""
    
    def __init__(self, llm=None):
        self.llm = llm or ChatCerebras(
            api_key=os.getenv("CEREBRAS_API_KEY"),
            model="qwen-3-32b",
        )
        self.agent_id = "data_ingestion_agent"
        self.kafka_config = {
            'bootstrap_servers': ['localhost:9092'],
            'consumer_timeout_ms': 5000
        }
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming data and update state"""
        timestamp = datetime.datetime.now().isoformat()
        
        try:
            # Connect to Kafka consumer for network logs
            consumer = KafkaConsumer(
                'network-logs',
                bootstrap_servers=self.kafka_config['bootstrap_servers'],
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                consumer_timeout_ms=self.kafka_config['consumer_timeout_ms']
            )

            network_logs = []
            for message in consumer:
                network_logs.append(message.value)
                if len(network_logs) >= 20:  # Get more logs for DDoS analysis
                    break
            
            consumer.close()

            if not network_logs:
                # Simulate network logs for demo
                network_logs = self._generate_demo_logs(timestamp)
            
            logs_text = "\n".join([str(log) for log in network_logs])
            
            # Analyze logs for DDoS patterns
            analysis = self._analyze_logs(logs_text)
            
            metadata = {
                "timestamp": timestamp,
                "logs_processed": len(network_logs),
                "processed_by": self.agent_id,
                "source_system": "Kafka Network Logs",
                "analysis": analysis,
                "sample_logs": network_logs[:5],
                "total_packets": sum(log.get('packets', 0) for log in network_logs),
                "unique_sources": len(set(log.get('src_ip', '') for log in network_logs)),
                "risk_level": self._extract_risk_level(analysis)
            }
        
        except Exception as e:
            metadata = {
                "timestamp": timestamp,
                "error": str(e),
                "processed_by": self.agent_id,
                "source_system": "Kafka Network Logs",
                "risk_level": "UNKNOWN"
            }
        
        # Update state
        state["threat_metadata"] = metadata
        state["timestamp"] = timestamp
        state["network_logs_summary"] = metadata.get("analysis", "No analysis available")
        state["messages"].append({
            "role": "system", 
            "content": f"Network logs ingested: {metadata.get('logs_processed', 0)} entries analyzed"
        })
        
        return state
    
    def _generate_demo_logs(self, timestamp: str) -> List[Dict]:
        """Generate demo network logs for testing"""
        return [
            {"src_ip": "192.168.1.100", "dst_ip": "10.0.0.1", "protocol": "TCP", "port": 80, "packets": 1000, "timestamp": timestamp},
            {"src_ip": "192.168.1.101", "dst_ip": "10.0.0.1", "protocol": "TCP", "port": 80, "packets": 1500, "timestamp": timestamp},
            {"src_ip": "192.168.1.102", "dst_ip": "10.0.0.1", "protocol": "TCP", "port": 80, "packets": 2000, "timestamp": timestamp},
            {"src_ip": "192.168.1.103", "dst_ip": "10.0.0.1", "protocol": "UDP", "port": 53, "packets": 5000, "timestamp": timestamp},
            {"src_ip": "192.168.1.104", "dst_ip": "10.0.0.1", "protocol": "TCP", "port": 443, "packets": 3000, "timestamp": timestamp}
        ]
    
    def _analyze_logs(self, logs_text: str) -> str:
        """Analyze network logs for DDoS patterns"""
        analysis_prompt = f"""
        Analyze these network logs for potential DDoS attack patterns:
    
        Network Logs:
        {logs_text}
    
        Look for DDoS indicators such as:
        - High packet volume from single/multiple sources
        - Unusual traffic patterns to single destination
        - Protocol flooding (TCP/UDP/ICMP)
        - Port scanning activities
        - Bandwidth consumption anomalies
        
        Provide analysis including:
        - Total Packets: Sum of all packet counts
        - Unique Source IPs: Count of distinct source addresses
        - Top Target: Most targeted destination IP
        - Suspicious Patterns: Any DDoS-like behaviors
        - Traffic Volume: Assessment of traffic levels
        - Risk Level: LOW, MEDIUM, HIGH, or CRITICAL
        
        Keep response structured and security-focused.
        """
        
        response = self.llm.invoke(analysis_prompt)
        return response.content
    
    def _extract_risk_level(self, text: str) -> str:
        """Extract risk level from analysis text"""
        text_upper = text.upper()
        
        if "CRITICAL" in text_upper:
            return "CRITICAL"
        elif "HIGH" in text_upper:
            return "HIGH"
        elif "MEDIUM" in text_upper:
            return "MEDIUM"
        elif "LOW" in text_upper:
            return "LOW"
        else:
            return "UNKNOWN"
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["network_log_ingestion", "ddos_pattern_analysis", "kafka_integration"],
            "input_requirements": ["sensor_alert"],
            "output_provides": ["threat_metadata", "network_logs_summary", "timestamp"]
        }