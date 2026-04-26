from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(title="Sample Resume Agent")


class AgentInput(BaseModel):
    input: object


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/")
async def process(payload: AgentInput) -> dict[str, object]:
    return {"result": "processed input", "input": payload.input}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=9001)
