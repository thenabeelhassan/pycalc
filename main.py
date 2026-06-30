from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import json
import os
from datetime import datetime

app = FastAPI()

templates = Jinja2Templates(directory="templates")

DB_FILE = "history.json"


def load_history():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump([], f)

    with open(DB_FILE, "r") as f:
        return json.load(f)


def save_history(history):
    with open(DB_FILE, "w") as f:
        json.dump(history, f, indent=4)


def calculate(a, b, operation):
    if operation == "+":
        return a + b
    elif operation == "-":
        return a - b
    elif operation == "*":
        return a * b
    elif operation == "/":
        if b == 0:
            return "Cannot divide by zero"
        return a / b
    return "Invalid Operation"


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    history = load_history()
    return templates.TemplateResponse(
     request=request,
     name="index.html",
     context={
         "result": None,
         "history": list(reversed(history))
       },
    )


@app.post("/", response_class=HTMLResponse)
async def compute(
    request: Request,
    num1: float = Form(...),
    num2: float = Form(...),
    operation: str = Form(...),
):
    result = calculate(num1, num2, operation)

    history = load_history()

    history.append(
        {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "expression": f"{num1} {operation} {num2}",
            "result": result,
        }
    )

    save_history(history)

    return templates.TemplateResponse(
	request=request,
        name="index.html",
        context={
            "result": result,
            "history": list(reversed(history)),
        },
    )


@app.get("/clear")
async def clear():
    save_history([])
    return {"message": "History cleared"}
