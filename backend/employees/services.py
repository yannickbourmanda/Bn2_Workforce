from datetime import timedelta

from employees.models import Employment


def record_employment_status_transition(employee, status, effective_date, end_period=False):
    current = (
        Employment.objects.select_for_update()
        .filter(employee=employee, end_date__isnull=True)
        .order_by("-start_date")
        .first()
    )
    if current and current.start_date > effective_date:
        raise ValueError("Employment status transition predates the current employment period.")
    if current and current.start_date == effective_date:
        current.status = status
        if end_period:
            current.end_date = effective_date
        current.save(update_fields=["status", "end_date"])
        return current
    if current:
        current.end_date = effective_date - timedelta(days=1)
        current.save(update_fields=["end_date"])
    return Employment.objects.create(
        employee=employee,
        job_title=employee.job_title,
        department=employee.department,
        employment_type=employee.employment_type,
        status=status,
        start_date=effective_date,
        end_date=effective_date if end_period else None,
        manager=employee.manager,
    )
