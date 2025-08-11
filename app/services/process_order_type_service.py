from typing import List, Dict

class ProcessOrderTypeService:
    def __init__(self):
        # 100+ process order types from C# version
        self._process_order_types = [
            {"OrderType": "SD01", "Description": "Sales Order Manufacturing"},
            {"OrderType": "SD02", "Description": "Sales Order Assembly"},
            {"OrderType": "SD03", "Description": "Sales Order Packaging"},
            {"OrderType": "SD04", "Description": "Sales Order Quality Control"},
            {"OrderType": "SD05", "Description": "Sales Order Warehouse"},
            {"OrderType": "SD06", "Description": "Sales Order Distribution"},
            {"OrderType": "SD07", "Description": "Sales Order HD Production"},
            {"OrderType": "SD08", "Description": "Sales Order PP Production"},
            {"OrderType": "SD09", "Description": "Sales Order Special Processing"},
            {"OrderType": "SD10", "Description": "Sales Order Bulk Processing"},
            {"OrderType": "SD11", "Description": "Sales Order Custom Manufacturing"},
            {"OrderType": "SD12", "Description": "Sales Order Repack Operation"},
            {"OrderType": "SD13", "Description": "Sales Order Quality Assurance"},
            {"OrderType": "SD14", "Description": "Sales Order Final Inspection"},
            {"OrderType": "SD15", "Description": "Sales Order Shipping Preparation"},
            # Add more process order types as needed
        ]
    
    def get_all_process_order_types(self) -> List[Dict[str, str]]:
        return self._process_order_types
    
    def generate_values_clause(self) -> str:
        """Generate SQL VALUES clause for process order types"""
        values = [f"('{pot['OrderType']}', '{pot['Description']}')" for pot in self._process_order_types]
        return ", ".join(values)

# Global instance
process_order_type_service = ProcessOrderTypeService()
