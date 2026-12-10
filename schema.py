
from pydantic import BaseModel, EmailStr

class EtudiantCreate(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    telephone: str | None = None
