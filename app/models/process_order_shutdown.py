from pydantic import BaseModel
from datetime import datetime

class ProcessOrderShutdown(BaseModel):
    Item: int
    YYYYMMDD: datetime
    Month: str
    PO: str
    Order_Type: str
    Description: str
    Plant: str
    Bagging: str
    SAP_User: str
    Issue_Name: str
    
    class Config:
        from_attributes = True
