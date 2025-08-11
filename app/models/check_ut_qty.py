from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional, Union

class CheckUtQty(BaseModel):
    WERKS: str
    BUDAT: Optional[datetime] = None
    AUFNR: str
    MATNR: str
    ARBPL: str
    BWART: str
    ZIBUTE002_QTY: Optional[float] = None
    Electric_Day: Optional[datetime] = None
    ZIBMBE002_QTY: Optional[float] = None
    im_balance: Optional[Union[str, float]] = None
    
    @field_validator('im_balance', mode='before')
    @classmethod
    def validate_im_balance(cls, v):
        if v is None:
            return None
        if isinstance(v, str):
            # If it's a string like 'Y' or 'N', keep as string
            if v.upper() in ['Y', 'N']:
                return v
            # Try to convert numeric strings to float
            try:
                return float(v)
            except ValueError:
                return v
        return v
    
    model_config = {"from_attributes": True}
