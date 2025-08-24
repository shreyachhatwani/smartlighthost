import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from agents.cybersecurity.agent_executor import CybersecurityAgentExecutor  # ✅ correct class

app = FastAPI(title="Cybersecurity Manager API")

# Initialize executor
executor = CybersecurityAgentExecutor()

class InputRequest(BaseModel):
    input: str

@app.post("/execute")
async def execute_task(request: InputRequest):
    # Since executor.execute is async, we need to await it
    result = await executor.execute(request.input)
    return {"result": result}

if __name__ == "__main__":
    uvicorn.run("agents.cybersecurity.main:app", host="0.0.0.0", port=8001, reload=True)
