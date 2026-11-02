from fastapi import FastAPI

app = FastAPI()

@app.get("/saude")
def saude():
    r1 = {"status": "ok"}
    return r1
