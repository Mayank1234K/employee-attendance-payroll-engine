from processor import PayrollProcessor


def main():

    processor = PayrollProcessor(
        "data/employees.csv",
        "data/attendance.csv"
    )

    processor.validate_attendance()

    attendance_summary = (
        processor.generate_attendance_summary()
    )

    payroll_report = (
        processor.generate_payroll_report(
            attendance_summary
        )
    )

    processor.save_reports(
        attendance_summary,
        payroll_report
    )

    print("Reports generated successfully!")
    print("Files saved in outputs folder")


if __name__ == "__main__":
    main()