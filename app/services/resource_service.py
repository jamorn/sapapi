from typing import List, Dict

class ResourceService:
    def __init__(self):
        self._resources = [
            {"ARBPL": "130520G1", "LineDescription": "HD/25kg"},
            {"ARBPL": "130530G1", "LineDescription": "HD/Jumbo/AB"},
            {"ARBPL": "130590G1", "LineDescription": "HD/Seabulk"},
            {"ARBPL": "130540G1", "LineDescription": "PP12/C/25kg"},
            {"ARBPL": "130550G1", "LineDescription": "PP12/JUMBO/A/PIPE"},
            {"ARBPL": "130580G1", "LineDescription": "PP12/A/25kg"},
            {"ARBPL": "130596G1", "LineDescription": "PP12/JUMBO/B"},
            {"ARBPL": "130597G1", "LineDescription": "PP12/JUMBO/C"},
            {"ARBPL": "130560G1", "LineDescription": "PP3/AB/25kg"},
            {"ARBPL": "130570G1", "LineDescription": "PP3/JUMBO"},
            {"ARBPL": "130592G1", "LineDescription": "PPC/A/25kg"},
            {"ARBPL": "130593G1", "LineDescription": "PPC/B/25kg"},
            {"ARBPL": "130594G1", "LineDescription": "PPC/Jumbo/A"},
            {"ARBPL": "130595G1", "LineDescription": "PPC/Jumbo/B"},
            {"ARBPL": "130591G1", "LineDescription": "PPE/CD/25kg"},
            {"ARBPL": "130510G1", "LineDescription": "Repack"}
        ]
    
    def get_all_resources(self) -> List[Dict[str, str]]:
        return self._resources
    
    def generate_values_clause(self) -> str:
        """Generate SQL VALUES clause for resources"""
        values = [f"('{r['ARBPL']}', '{r['LineDescription']}')" for r in self._resources]
        return ", ".join(values)

# Global instance
resource_service = ResourceService()
