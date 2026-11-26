"""Task 1: Python core, OOP, control flow, and custom exceptions."""
import csv
from pathlib import Path

class InvalidSalaryError(ValueError):
    """Raised when an employee salary is negative."""

class Employee:
    def __init__(self, name, salary):
        if salary < 0:
            raise InvalidSalaryError(f"Invalid salary: {salary}")
        self.name = name
        self.salary = salary

    def annual_salary(self):
        return self.salary * 12

    def get_details(self):
        return f"{self.name}: monthly salary ₹{self.salary:,.0f}"

class Manager(Employee):
    def __init__(self, name, salary, team_size):
        super().__init__(name, salary)
        self.team_size = team_size

    def get_details(self):
        return f"{super().get_details()}, team size: {self.team_size}"

def bonus(salary, rate=0.1, *extras, **options):
    amount = salary * rate + sum(extras)
    if "cap" in options:
        amount = min(amount, options["cap"])
    return amount

def main():
    data_path = Path(__file__).resolve().parents[1] / "data" / "employees.csv"
    with data_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    names_above_50000 = [row["name"] for row in rows if int(row["salary"]) > 50000]
    raised_salaries = list(map(lambda row: int(row["salary"]) * 1.10, rows))
    chennai_names = list(filter(
        lambda row: row["city"] == "Chennai", rows
    ))
    print(f"Above 50000: {names_above_50000}")
    print(f"Chennai: {[row['name'] for row in chennai_names]}")
    print(f"10% raised salaries: {[round(value, 2) for value in raised_salaries]}")
    print(f"Bonus example: {bonus(60000, 0.1, 500, 250, cap=6000)}")
    manager = Manager("Divya", 75000, 3)
    print(manager.get_details())
    print(f"Annual salary: ₹{manager.annual_salary():,.0f}")

    salaries = [0, 30000, 52000, 90000, 68000]
    for salary in salaries:
        if salary == 0:
            continue
        if salary > 85000:
            break
        print(f"Processed salary: {salary}")

    try:
        Employee("Test", -500)
    except InvalidSalaryError as error:
        print(f"Error: {error}")
    finally:
        print("Transaction finished")

if __name__ == "__main__":
    main()
