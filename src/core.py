import re
import json
import os

class MaskerCore:
    def __init__(self, mapping_path):
        self.mapping_path = mapping_path
        self.mappings = []
        self.project_name = ""
        self.load_mapping()

    def load_mapping(self):
        if os.path.exists(self.mapping_path):
            with open(self.mapping_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.project_name = data.get("project", "DefaultProject")
                self.mappings = data.get("mappings", [])
        else:
            self.mappings = []

    def mask(self, text):
        """
        Replaces 'real' names with 'dummy' names for items where mask is True.
        """
        result = text
        # Sort mappings by length of 'real' descending to avoid greedy matches if word boundaries aren't enough
        # but the requirement specifies word boundaries.
        for item in self.mappings:
            if item.get("mask", True):
                real = item["real"]
                dummy = item["dummy"]
                if not dummy:
                    continue
                # Use word boundaries to prevent partial matches (e.g., 'id' in 'user_id')
                pattern = r'\b' + re.escape(real) + r'\b'
                result = re.sub(pattern, dummy, result)
        return result

    def unmask(self, text):
        """
        Replaces 'dummy' names back to 'real' names.
        Only processes items where mask is True and dummy is not empty.
        """
        result = text
        for item in self.mappings:
            if not item.get("mask", True):
                continue
            real = item["real"]
            dummy = item["dummy"]
            if not dummy:
                continue
            # Use word boundaries for dummy names as well
            pattern = r'\b' + re.escape(dummy) + r'\b'
            result = re.sub(pattern, real, result)
        return result

    def process_file(self, input_path, output_path, mode='mask'):
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if mode == 'mask':
            processed_content = self.mask(content)
        else:
            processed_content = self.unmask(content)
            
        # Ensure output directory exists
        out_dir = os.path.dirname(output_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(processed_content)
