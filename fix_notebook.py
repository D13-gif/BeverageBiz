import json

with open('D:/tugas kuliah/uts mosi/BeverageBiz-Research/notebooks/02_system_dynamics_model.ipynb', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Find and fix the BASE_DIR cell
for cell in data['cells']:
    if cell['cell_type'] == 'code' and 'BASE_DIR = Path' in ''.join(cell['source']):
        new_source = [
            'import pandas as pd\n',
            'import numpy as np\n',
            'import matplotlib.pyplot as plt\n',
            'import seaborn as sns\n',
            'import json\n',
            'from pathlib import Path\n',
            'from datetime import datetime\n',
            '\n',
            '# Setup paths - use absolute path\n',
            'BASE_DIR = Path("D:/tugas kuliah/uts mosi/BeverageBiz-Research")\n',
            'DATA_DIR = BASE_DIR / "dataset" / "processed"\n',
            'RESULTS_DIR = BASE_DIR / "results" / "simulation_runs"\n',
            'RESULTS_DIR.mkdir(parents=True, exist_ok=True)\n',
            '\n',
            'print(f"Base dir: {BASE_DIR}")\n',
            'print(f"Data dir: {DATA_DIR}")\n',
            'print(f"Results dir: {RESULTS_DIR}")\n'
        ]
        cell['source'] = new_source
        print('Fixed BASE_DIR cell')
        break

with open('D:/tugas kuliah/uts mosi/BeverageBiz-Research/notebooks/02_system_dynamics_model.ipynb', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)
print('Done')