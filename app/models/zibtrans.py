from pydantic import BaseModel
from typing import Optional

class Zibtrans(BaseModel):
    budat: str
    matnr: str
    batch: str
    mvt: str
    po: str
    LineDescr: str
    werks: str
    lgort: str
    mass: float
    FollowOn: str
    remark: str
    remark2: str
    remark3: str
    
    class Config:
        from_attributes = True
