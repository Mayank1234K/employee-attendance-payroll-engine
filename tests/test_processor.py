import unittest

from src.processor import PayrollProcessor


class TestPayrollProcessor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.processor = PayrollProcessor(
            "data/employees.csv",
            "data/attendance.csv"
        )

        cls.processor.validate_attendance()

    def test_invalid_employee_rejected(self):

        employees = set(
            self.processor.employees_df["employee_id"]
        )

        for emp_id in (
            self.processor.attendance_df["employee_id"]
        ):
            self.assertIn(emp_id, employees)

    def test_invalid_date_ignored(self):

        for date in (
            self.processor.attendance_df["date"]
        ):
            self.assertTrue(
                self.processor.is_valid_date(date)
            )

    def test_attendance_count(self):

        summary = (
            self.processor.generate_attendance_summary()
        )

        employee = summary[
            summary["employee_id"] == "E001"
        ].iloc[0]

        self.assertEqual(
            employee["total_present_days"],
            1
        )

        self.assertEqual(
            employee["total_absent_days"],
            1
        )

    def test_salary_deduction(self):

        summary = (
            self.processor.generate_attendance_summary()
        )

        payroll = (
            self.processor.generate_payroll_report(
                summary
            )
        )

        employee = payroll[
            payroll["employee_id"] == "E004"
        ].iloc[0]

        expected = (55000 / 30) * 2

        self.assertEqual(
            employee["total_deductions"],
            expected
        )

    def test_final_salary_calculation(self):

        summary = (
            self.processor.generate_attendance_summary()
        )

        payroll = (
            self.processor.generate_payroll_report(
                summary
            )
        )

        employee = payroll[
            payroll["employee_id"] == "E004"
        ].iloc[0]

        expected_salary = (
            55000 - ((55000 / 30) * 2)
        )

        self.assertEqual(
            employee["final_salary"],
            expected_salary
        )


if __name__ == "__main__":
    unittest.main()