from typing import List, Dict

class BaggingUnitService:
    def __init__(self):
        self._bagging_units = [
            {"WERKS": "1301", "UnitName": "HD"},
            {"WERKS": "1305", "UnitName": "PP"},
            {"WERKS": "1311", "UnitName": "HD"},
            {"WERKS": "1312", "UnitName": "HD"},
            {"WERKS": "1324", "UnitName": "PP"}
        ]
    
    def get_all_bagging_units(self) -> List[Dict[str, str]]:
        return self._bagging_units
    
    def generate_case_when(self) -> str:
        """Generate SQL CASE WHEN for bagging units"""
        cases = [f"WHEN a.WERKS = '{unit['WERKS']}' THEN '{unit['UnitName']}'" 
                for unit in self._bagging_units]
        return f"CASE {' '.join(cases)} ELSE 'HD' END"

# Global instance
bagging_unit_service = BaggingUnitService()
