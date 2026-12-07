from datetime import date

from accounts.models import Permission, Role, User
from employees.models import Employee
from organisation.models import Department, Organisation


class WorkforceTestData:
    def create_user(self, role_code, permissions=(), email=None):
        email = email or f"{role_code}.{User.objects.count()}@bn2.prototype"
        role, _ = Role.objects.get_or_create(
            code=role_code,
            defaults={
                "name": role_code.replace("_", " ").title(),
                "is_privileged": role_code in {"super_admin", "it_admin", "executive"},
            },
        )
        permission_records = []
        for code in permissions:
            permission, _ = Permission.objects.get_or_create(
                code=code,
                defaults={"name": code, "category": code.split(".", 1)[0]},
            )
            permission_records.append(permission)
        role.permissions.set(permission_records)
        return User.objects.create_user(
            username=email,
            email=email,
            password="TestPassword!2026",
            role=role,
            first_name="Test",
            last_name=role.name.split()[-1],
        )

    def create_organisation(self):
        self.organisation = Organisation.objects.create(name="Fictional Workforce", is_demo=True)
        self.department = Department.objects.create(
            organisation=self.organisation,
            name="Operations",
            code="OPS",
        )

    def create_employee(self, user=None, department=None, number=None, manager=None, **overrides):
        employee_count = Employee.objects.count() + 1
        values = {
            "organisation": self.organisation,
            "user": user,
            "employee_number": number or f"TEST-{employee_count:04d}",
            "first_name": f"Employee{employee_count}",
            "last_name": "Example",
            "work_email": f"employee{employee_count}@bn2.prototype",
            "job_title": "Workforce Specialist",
            "department": department or self.department,
            "manager": manager,
            "employment_type": "permanent",
            "status": "active",
            "work_arrangement": "hybrid",
            "hire_date": date(2024, 1, 1),
        }
        values.update(overrides)
        return Employee.objects.create(**values)
