from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import pandas as pd
import os, uuid
from .llm_stub import answer_nl_query
from .utils import save_chart_from_df

app = FastAPI(title="AI Data Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "..", "uploads")
CHART_DIR = os.path.join(UPLOAD_DIR, "charts")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHART_DIR, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

DATA_STORE = {}

class UploadResponse(BaseModel):
    file_id: str
    sheets: list

class QueryRequest(BaseModel):
    file_id: str
    sheet: str | None = None
    query: str

@app.post("/upload", response_model=UploadResponse)
async def upload_excel(file: UploadFile = File(...)):
    contents = await file.read()
    file_id = str(uuid.uuid4())
    filename = f"{file_id}_{file.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(contents)

    try:
        sheets = pd.read_excel(path, sheet_name=None)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not read Excel: {e}")

    normalized = {}
    for sheet_name, df in sheets.items():
        df = df.copy()
        df.columns = [f"col_{i}" if (str(c).lower().startswith("unnamed") or c is None or str(c).strip() == "") else c for i, c in enumerate(df.columns)]
        df = df.replace({pd.NA: None})
        normalized[sheet_name] = df

    DATA_STORE[file_id] = {"filename": filename, "sheets": normalized}
    return {"file_id": file_id, "sheets": list(normalized.keys())}

@app.post("/query")
async def query_data(req: QueryRequest):
    if req.file_id not in DATA_STORE:
        raise HTTPException(status_code=404, detail="File not found")

    sheets = DATA_STORE[req.file_id]["sheets"]
    sheet_name = req.sheet or list(sheets.keys())[0]
    if sheet_name not in sheets:
        raise HTTPException(status_code=404, detail="Sheet not found")

    df = sheets[sheet_name]
    intent = answer_nl_query(query=req.query, columns=list(df.columns), sample=df.head(5))

    if intent.get("type") == "agg":
        groupby = intent.get("groupby")
        agg_col = intent.get("agg_col")
        func = intent.get("func", "sum")
        if groupby not in df.columns or agg_col not in df.columns:
            return {"error": "Columns referenced by LLM not found in sheet", "intent": intent}
        try:
            res = df.groupby(groupby)[agg_col].agg(func).reset_index()
        except Exception as e:
            return {"error": f"Aggregation failed: {e}", "intent": intent}
        chart_path = save_chart_from_df(res, CHART_DIR)
        return {"table": res.to_dict(orient="records"), "chart": chart_path, "intent": intent}

    elif intent.get("type") == "table":
        return {"table": df.head(50).to_dict(orient="records"), "intent": intent}

    else:
        return {"message": "LLM could not determine an actionable instruction.", "intent": intent}
