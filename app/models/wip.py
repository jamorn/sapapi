from pydantic import BaseModel

class Wip(BaseModel):
    Item: int
    BUDAT: str
    ARBPL: str
    LineDescr: str
    PO: str
    WIP: str
    
    class Config:
        from_attributes = True
