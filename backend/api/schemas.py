from pydantic import BaseModel
from typing import Optional

class StartInterviewRequest(BaseModel):
    interview_type: str
    difficulty: str
    repo_full_name: Optional[str] = None

class ChatRequest(BaseModel):
    message: str

class UploadPDFRequest(BaseModel):
    pdf_path: str