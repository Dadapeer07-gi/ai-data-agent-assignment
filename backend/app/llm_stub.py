import os, json
import openai

OPENAI_KEY = os.getenv('OPENAI_API_KEY')
if not OPENAI_KEY:
    openai.api_key = None
else:
    openai.api_key = OPENAI_KEY

SYSTEM_PROMPT = """You are an expert data analyst. Given column names and a small sample of rows, and a user's natural language question, return a strict JSON (no surrounding text) with one of the following shapes:
1) {"type":"table"}
2) {"type":"agg", "groupby":"<column>", "agg_col":"<column>", "func":"sum|mean|count"}
3) {"type":"unknown"}

Use only column names present in the "columns" list. Keep the JSON minimal. If unsure, return type "unknown".
"""

def answer_nl_query(query: str, columns: list, sample):
    if not openai.api_key:
        q = query.lower()
        if any(w in q for w in ["group by", "grouped", "sum", "total", "by", "aggregate"]):
            str_cols = [c for c in columns if isinstance(c, str)]
            num_cols = []
            for c in columns:
                try:
                    if c in sample and (str(sample[c].dtype).startswith('int') or str(sample[c].dtype).startswith('float')):
                        num_cols.append(c)
                except Exception:
                    continue
            group = str_cols[0] if str_cols else (columns[0] if columns else None)
            agg = num_cols[0] if num_cols else (columns[-1] if columns else None)
            return {"type":"agg", "groupby": group, "agg_col": agg, "func": "sum"}
        if any(w in q for w in ["show", "list", "top", "head", "sample"]):
            return {"type": "table"}
        return {"type": "unknown"}

    prompt = f"Columns: {columns}\nSample: {sample.to_dict(orient='records')}\nUser question: {query}\nReply only with JSON as described."
    try:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":prompt}],
            temperature=0
        )
        text = resp['choices'][0]['message']['content']
        parsed = json.loads(text.strip())
        return parsed
    except Exception as e:
        return {"type":"unknown","error": str(e)}
