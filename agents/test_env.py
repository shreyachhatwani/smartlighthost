from dotenv import load_dotenv
import os

# Load variables from .env
load_dotenv()

pinecone_key = os.getenv("PINECONE_API_KEY")
cerebras_key = os.getenv("CEREBRAS_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

print("Pinecone Key:", pinecone_key)
print("Cerebras Key:", cerebras_key)
print("OpenAI Key:", openai_key)
