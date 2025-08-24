import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
# from agent_executor import HostAgentExecutor
from Host_agent.agent_executor import HostAgentExecutor
from agents.cybersecurity.agent_executor import AgentExecutor

app = FastAPI(title="Host Agent")
executor = HostAgentExecutor()

class InputRequest(BaseModel):
    input: str

@app.post("/execute")
async def execute_task(request: InputRequest):
    result = await executor.execute(request.input)
    return {"result": result}

if __name__ == "__main__":
    # Host Agent listens on :8000
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
