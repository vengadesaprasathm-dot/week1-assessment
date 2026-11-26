# Exported analysis entry point for Task 4.\nfrom pathlib import Path\nimport sys\nsys.path.insert(0, str((Path(__file__).resolve().parents[2] / 'Task-3' / 'src')))\nfrom data_analysis import run_analysis\n\nif __name__ == '__main__':\n    run_analysis()\n
"""Task 4: Week 1 Employee Data Analysis."""

from pathlib import Path
import sys

# Locate the main assessment project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Locate Task-3 source code
TASK3_SRC = PROJECT_ROOT / "Task-3" / "src"

# Verify the source folder exists
if not TASK3_SRC.exists():
    raise FileNotFoundError(f"Task-3 source folder not found: {TASK3_SRC}")

# Add Task-3 source folder to Python path
sys.path.insert(0, str(TASK3_SRC))

# Import analysis function from Task-3
from data_analysis import run_analysis


def main():
    """Execute the employee data analysis."""
    print("Starting Week 1 Employee Data Analysis...")
    run_analysis()
    print("Analysis completed successfully!")


if __name__ == "__main__":
    main()
