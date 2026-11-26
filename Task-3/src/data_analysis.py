"""Task 3: NumPy, Pandas data cleaning, aggregation, joins, and charts."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data"
REPORTS = BASE / "reports"
REPORTS.mkdir(exist_ok=True)

def run_analysis():
    marks = np.array([[78, 82, 91], [65, 74, 80], [88, 90, 84], [72, 68, 75]])
    weights = np.array([0.4, 0.35, 0.25])
    print("Marks shape:", marks.shape)
    print("Student averages:", marks.mean(axis=1))
    print("Subject averages:", marks.mean(axis=0))
    print("With grace marks:", marks + 5)
    print("Weighted scores:", np.dot(marks, weights))

    employees = pd.read_csv(DATA / "employees.csv")
    print("\\nEmployee data info:")
    employees.info()
    print("\\nDescriptive statistics:\\n", employees.describe(include="all"))
    print("\\nFirst rows using loc:\\n", employees.loc[0:2, ["name", "department", "salary"]])
    print("\\nFirst rows using iloc:\\n", employees.iloc[0:3, :])
    print("\\nSalary above 50000:\\n", employees.loc[employees["salary"] > 50000])

    # Add two missing salaries and a duplicate record for a reproducible cleaning exercise.
    # Add two missing salaries and one duplicate record for a reproducible cleaning exercise.
    dirty = pd.concat([employees, employees.iloc[[0]]], ignore_index=True)
    dirty.loc[1, "salary"] = np.nan
    dirty.loc[2, "salary"] = np.nan
    dirty = dirty.drop_duplicates()
    dirty["salary"] = dirty["salary"].fillna(dirty["salary"].median()).round().astype(int)
    dirty["id"] = dirty["id"].astype(int)
    dirty.to_csv(DATA / "employees_cleaned.csv", index=False)
    print("\\nCleaned data rows:", len(dirty))

    departments = pd.DataFrame([
        ["Sales", "Ramesh", 250000], ["HR", "Lakshmi", 180000],
        ["IT", "Sanjay", 500000], ["Finance", "Meera", 300000],
        ["Marketing", "Anand", 220000]
    ], columns=["department", "head", "budget"])
    departments.to_csv(DATA / "departments.csv", index=False)

    summary = dirty.groupby("department").agg(
        headcount=("id", "count"),
        average_salary=("salary", "mean"),
        maximum_salary=("salary", "max")
    ).reset_index()
    print("\\nDepartment summary:\\n", summary)
    dept = pd.read_csv(DATA / "departments.csv")
    print("\\nInner join:\\n", pd.merge(summary, dept, on="department", how="inner"))
    print("\\nLeft join:\\n", pd.merge(summary, dept, on="department", how="left"))
    outer = pd.merge(summary, dept, on="department", how="outer", indicator=True)
    print("\\nOuter join:\\n", outer)
    no_employees = outer.loc[outer["headcount"].isna(), "department"].tolist()
    print("Departments with no employees:", no_employees)

    # Four charts, each saved as a standalone PNG with labels, title and legend.
    charts = [
        ("bar", summary["department"], summary["headcount"],
         "Employee Headcount by Department", "Department", "Headcount"),
        ("histogram", dirty["salary"], None,
         "Employee Salary Distribution", "Salary (INR)", "Frequency"),
        ("scatter", dirty["id"], dirty["salary"],
         "Employee ID vs Salary", "Employee ID", "Salary (INR)"),
        ("line", summary["department"], summary["average_salary"],
         "Average Salary by Department", "Department", "Average Salary (INR)")
    ]
    insights = {
        "bar": f"IT has the largest headcount with {int(summary.loc[summary.department == 'IT', 'headcount'].iloc[0])} employees.",
        "histogram": "The salary distribution shows most employee salaries concentrated between ₹30,000 and ₹75,000.",
        "scatter": "The scatter plot compares each employee record's ID with salary to show salary variation.",
        "line": "The average-salary line chart highlights differences in average pay across departments."
    }
    for kind, x, y, title, xlabel, ylabel in charts:
        fig, ax = plt.subplots(figsize=(8, 5))
        if kind == "bar":
            ax.bar(x, y, label="Employees")
        elif kind == "histogram":
            ax.hist(x, bins=6, label="Salary frequency", edgecolor="black")
        elif kind == "scatter":
            ax.scatter(x, y, label="Employees")
        else:
            ax.plot(x, y, marker="o", label="Average salary")
        ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
        ax.legend(); fig.tight_layout()
        fig.savefig(REPORTS / f"{kind}_chart.png", dpi=150)
        plt.close(fig)
        print(f"{kind.title()} insight: {insights[kind]}")

if __name__ == "__main__":
    run_analysis()
