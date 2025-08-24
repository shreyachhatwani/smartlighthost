import httpx

class HostAgentExecutor:
    """Routes input to the correct Manager Agent.
    For now ONLY Cybersecurity is active; Weather/Lighting are commented out.
    """

    async def execute(self, task: str):
        task = task or "No input provided"

        async with httpx.AsyncClient() as client:
            # ✅ Cybersecurity Manager (ACTIVE)
            if "attack" in task.lower() or "ddos" in task.lower() or "threat" in task.lower():
                response = await client.post(
                    "http://localhost:8001/execute",
                    json={"input": task}
                )

            # 🔒 Lighting Manager (COMMENTED OUT FOR NOW)
            # elif "light" in task.lower() or "lighting" in task.lower():
            #     response = await client.post(
            #         "http://localhost:8002/execute",
            #         json={"input": task}
            #     )

            # 🔒 Weather Manager (COMMENTED OUT FOR NOW)
            # elif "weather" in task.lower() or "forecast" in task.lower():
            #     response = await client.post(
            #         "http://localhost:8003/execute",
            #         json={"input": task}
            #     )

            else:
                return "Host: Unknown request (only cybersecurity routing is enabled right now)"

        data = response.json()
        # Expecting {"result": {...}} from the manager API
        return data.get("result", "No result from manager")
