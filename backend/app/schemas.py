from pydantic import BaseModel
from typing import List, Optional

class UploadResponse(BaseModel):
    file_id: str
    sheets: List[str]

class QueryRequest(BaseModel):
    file_id: str
    sheet: Optional[str]
    query: str
