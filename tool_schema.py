from typing import Callable, Dict, Any

class Tool:
    name: str
    description: str
    parameters: Dict[str, Any]   
    function: Callable[..., Any]

    def __init__(self, name, description, parameters, function: Callable):
        '''
        same tool callback structure, 
        just moved here.
        '''
        self.function = function
        self.parameters = parameters
        self.name = name
        self.description = description

    def jsonify(self) -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            }
        }
