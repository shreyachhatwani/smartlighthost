import os
import time
from typing import Dict, List, Any
#CHANGED
# from langchain.document_loaders import PyPDFLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

#from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_pinecone import PineconeVectorStore
# from langchain_pinecone import Pinecone

from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv



load_dotenv()

class RAGRetrievalAgent:
    """Agent responsible for retrieving DDoS threat intelligence from knowledge base"""
    
    def __init__(self):
        self.agent_id = "rag_retrieval_agent"
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.pinecone_api_key = os.getenv("PINECONE_API_KEY")
        self.index_name = "ddos-threat-intel"
        self.vector_store = self._setup_vector_store()
    
    def _setup_vector_store(self) -> PineconeVectorStore:
        """Set up Pinecone vector store for DDoS threat intelligence"""
        if not self.pinecone_api_key:
            return None
            
        pc = Pinecone(api_key=self.pinecone_api_key)
        
        try:
            existing_indexes = pc.list_indexes().names()

            if self.index_name not in existing_indexes:
                pc.create_index(
                    name=self.index_name,
                    dimension=384,
                    metric='cosine',
                    spec=ServerlessSpec(
                        cloud='aws',
                        region='us-east-1'
                    )
                )
                time.sleep(10)

            index = pc.Index(self.index_name)
            stats = index.describe_index_stats()
            
            if stats.total_vector_count > 0:
                return PineconeVectorStore(
                    index=index,
                    embedding=self.embeddings
                )

            # Load DDoS knowledge base
            file_path = r"C:\Users\Shreya\Smart_Lighting_Project\agents\cybersecurity\DDoS_Book.pdf" 
            loader = PyPDFLoader(file_path)
            documents = loader.load()

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )
            docs = text_splitter.split_documents(documents)

            vector_store = PineconeVectorStore.from_documents(
                documents=docs,
                embedding=self.embeddings,
                index_name=self.index_name
            )

            return vector_store

        except Exception as e:
            print(f"Error setting up Pinecone vector store: {e}")
            return None
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve relevant DDoS mitigation documents"""
        alert = state.get("sensor_alert", "")
        classification = state.get("classification", "")
        
        # Create search query for DDoS-specific knowledge
        search_query = f"DDoS {classification} attack mitigation response protocol defense"
        
        try:
            if self.vector_store:
                docs = self.vector_store.similarity_search(search_query, k=5)
                
                retrieved_docs = []
                for i, doc in enumerate(docs):
                    retrieved_docs.append({
                        "content": doc.page_content,
                        "metadata": doc.metadata,
                        "relevance_score": 0.95 - (i * 0.1)
                    })
            else:
                # Fallback DDoS knowledge
                retrieved_docs = self._get_fallback_knowledge(classification)
                
        except Exception as e:
            retrieved_docs = [{
                "content": f"Error retrieving DDoS intelligence: {str(e)}. Use standard DDoS mitigation procedures.",
                "metadata": {"error": str(e)},
                "relevance_score": 0.0
            }]
        
        # Update state
        state["retrieved_docs"] = retrieved_docs
        state["messages"].append({
            "role": "assistant",
            "content": f"Retrieved {len(retrieved_docs)} DDoS mitigation documents from knowledge base"
        })
        
        return state
    
    def _get_fallback_knowledge(self, classification: str) -> List[Dict]:
        """Provide fallback DDoS knowledge when vector store is unavailable"""
        return [{
            "content": """DDoS Attack Response Protocol:
1. IMMEDIATE: Activate rate limiting and traffic filtering
2. ANALYZE: Identify attack vectors and source patterns  
3. MITIGATE: Deploy upstream filtering and traffic shaping
4. COMMUNICATE: Notify stakeholders and ISP if needed
5. DOCUMENT: Log attack details for forensic analysis""",
            "metadata": {"source": "DDoS_Response_Guide", "severity": classification},
            "relevance_score": 0.8
        }]
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Return agent capabilities for A2A protocol"""
        return {
            "agent_id": self.agent_id,
            "capabilities": ["knowledge_retrieval", "vector_search", "ddos_intelligence"],
            "input_requirements": ["sensor_alert", "classification"],
            "output_provides": ["retrieved_docs"]
        }