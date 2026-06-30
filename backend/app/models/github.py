from pydantic import BaseModel

class CloneRequest(BaseModel):
    url: str