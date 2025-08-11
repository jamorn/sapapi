from pydantic import BaseModel, Field
from typing import Optional

class Ibom(BaseModel):
    item: int = Field(alias="Item")
    budat: str = Field(alias="Budat")
    matnr: str = Field(alias="Matnr")
    batch: str = Field(alias="Batch")
    mvt: str = Field(alias="Mvt")
    po: str = Field(alias="Po")
    line_descr: str = Field(alias="LineDescr")
    werks: str = Field(alias="Werks")
    lgort: str = Field(alias="Lgort")
    arbpl: str = Field(alias="ARBPL")
    mass: float = Field(alias="Mass")
    follow_on: str = Field(alias="FollowOn")
    remark: str = Field(alias="Remark")
    remark2: str = Field(alias="Remark2")
    remark3: str = Field(alias="Remark3")
    
    model_config = {
        "from_attributes": True,
        "populate_by_name": True,
        "use_enum_values": True
    }
