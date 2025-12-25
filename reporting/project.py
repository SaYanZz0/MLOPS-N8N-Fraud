import pandas as pd
import os
import datetime
import sys

print("Python executable:", sys.executable)
print("Python version:", sys.version)

import evidently
# evidently 0.7+ compatibility
try:
    from evidently.report import Report
except ImportError:
    from evidently import Report

# Metric Presets
DataDriftPreset = None
TargetDriftPreset = None
ClassificationPreset = None

try:
    from evidently.presets import DataDriftPreset
except ImportError:
    pass

try:
    from evidently.presets import TargetDriftPreset
except ImportError:
    try:
         # Maybe in metric_preset?
         from evidently.metric_preset import TargetDriftPreset
    except ImportError:
         pass

try:
    from evidently.presets import ClassificationPreset
except ImportError:
    try:
        from evidently.metric_preset import ClassificationPreset
    except ImportError:
        pass

# Fallback or specific metrics can be used, but for now we proceed with what we have.
if DataDriftPreset is None:
     print("Warning: DataDriftPreset not found.")


try:
    from evidently.ui.workspace import Workspace
except ImportError:
    # evidently 0.4+ usually has these
    raise

# Paths
DATA_DIR = "/app/data" # Container path
WORKSPACE_PATH = "/app/reporting/workspace"

def main():
    print("Generating Report...")
    
    # Load Data
    try:
        ref_data = pd.read_csv(os.path.join(DATA_DIR, "ref_data.csv"))
    except FileNotFoundError:
        print("ref_data.csv not found. Skipping report generation.")
        return

    prod_file = os.path.join(DATA_DIR, "prod_data.csv")
    if os.path.exists(prod_file):
        prod_data = pd.read_csv(prod_file)
    else:
        print("prod_data.csv not found. Using ref_data as prod for init.")
        prod_data = ref_data.copy()
        
    if len(prod_data) == 0:
        print("prod_data is empty. Skipping.")
        return

    # Setup Workspace
    ws = Workspace.create(WORKSPACE_PATH)
    
    # Create Project if not exists
    project_name = "Fraud Detection Monitoring"
    project = None
    for p in ws.search_project(project_name):
        project = p
        break
    
    if project is None:
        project = ws.create_project(project_name)
        project.description = "Monitoring for Bank Fraud Detection System"
        project.save()

    # Create Report
    # We use Presets for simplicity
    # If prod data has target ('target' or 'is_fraud'?), we can calculate performance
    # In train.py we saved ref_data with 'target'.
    
    metrics = []
    if DataDriftPreset:
        metrics.append(DataDriftPreset())
    if TargetDriftPreset:
        metrics.append(TargetDriftPreset())
    
    if 'target' in prod_data.columns and not prod_data['target'].isnull().all():
        if ClassificationPreset:
            metrics.append(ClassificationPreset())
            
    if not metrics:
        print("No metrics available to generate report.")
        return

    report = Report(metrics=metrics)
    
    # Map column names if necessary
    # Evidently expects 'target' and 'prediction'
    # ref_data has 'target' and 'prediction' (from train.py)
    
    report.run(reference_data=ref_data, current_data=prod_data)
    
    # Add to Project
    ws.add_report(project.id, report)
    
    print(f"Report generated and added to project '{project_name}' at {datetime.datetime.now()}")

if __name__ == "__main__":
    main()
