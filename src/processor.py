import pandas as pd
from datetime import datetime
import os


class PayrollProcessor:

    def __init__(self, employees_file, attendance_file):

        self.employees_df = pd.read_csv(employees_file)
        self.attendance_df = pd.read_csv(attendance_file)

    def is_valid_date(self, date_string):

        try:
            datetime.strptime(date_string, "%Y-%m-%d")
            return True

        except ValueError:
            return False

    def validate_attendance(self):

        valid_employee_ids = set(
            self.employees_df["employee_id"]
        )

        valid_rows = []

        for _, row in self.attendance_df.iterrows():

            employee_id = row["employee_id"]
            date = row["date"]

            if employee_id not in valid_employee_ids:
                continue

            if not self.is_valid_date(date):
                continue

            valid_rows.append(row)

        self.attendance_df = pd.DataFrame(valid_rows)

    def generate_attendance_summary(self):

        summary = (
            self.attendance_df
            .groupby(["employee_id", "status"])
            .size()
            .unstack(fill_value=0)
        )

        summary["total_present_days"] = summary.get("P", 0)
        summary["total_absent_days"] = summary.get("A", 0)

        summary.reset_index(inplace=True)

        return summary[
            [
                "employee_id",
                "total_present_days",
                "total_absent_days"
            ]
        ]

    def generate_payroll_report(self, attendance_summary):

        payroll_df = pd.merge(
            self.employees_df,
            attendance_summary,
            on="employee_id",
            how="left"
        )

        payroll_df.fillna(0, inplace=True)

        payroll_df["salary_deduction_per_day"] = (
            payroll_df["monthly_salary"] / 30
        )

        payroll_df["total_deductions"] = (
            payroll_df["salary_deduction_per_day"]
            * payroll_df["total_absent_days"]
        )

        payroll_df["final_salary"] = (
            payroll_df["monthly_salary"]
            - payroll_df["total_deductions"]
        )

        return payroll_df[
            [
                "employee_id",
                "employee_name",
                "department",
                "monthly_salary",
                "total_present_days",
                "total_absent_days",
                "total_deductions",
                "final_salary"
            ]
        ]

    def save_reports(
        self,
        attendance_summary,
        payroll_report
    ):

        os.makedirs("outputs", exist_ok=True)

        attendance_summary.to_csv(
            "outputs/attendance_summary.csv",
            index=False
        )

        payroll_report.to_csv(
            "outputs/payroll_report.csv",
            index=False
        )