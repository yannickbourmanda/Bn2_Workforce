from django.core.management.base import BaseCommand
import os

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import Permission, Role, User, UserPreference
from accounts.rbac import PERMISSIONS, ROLE_DEFINITIONS
from employees.models import Employee
from organisation.models import Department, Organisation, Team, TeamMembership
from operations.models import LeaveType
from platform_ops.models import Notification


class Command(BaseCommand):
    help = "Seed isolated fictional demo data."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo data can only be seeded when DJANGO_DEBUG is enabled.")
        demo_password = os.getenv("BN2_DEMO_PASSWORD", "")
        if len(demo_password) < 16:
            raise CommandError("Set BN2_DEMO_PASSWORD to a local-only password of at least 16 characters.")

        for code, name, category in PERMISSIONS:
            Permission.objects.update_or_create(
                code=code,
                defaults={"name": name, "category": category, "description": "Prototype permission"},
            )

        roles = {}
        for code, definition in ROLE_DEFINITIONS.items():
            role, _ = Role.objects.update_or_create(
                code=code,
                defaults={
                    "name": definition["name"],
                    "description": definition["description"],
                    "is_privileged": definition["privileged"],
                },
            )
            role.permissions.set(Permission.objects.filter(code__in=definition["permissions"]))
            roles[code] = role

        org, _ = Organisation.objects.get_or_create(
            name="BN2 Demo Group",
            defaults={"legal_name": "BN2 Fictional Training Entity", "country": "Demo Country", "timezone": "UTC"},
        )
        departments = {}
        for code, name in [("ENG", "Engineering"), ("OPS", "Operations"), ("HR", "People"), ("FIN", "Finance")]:
            departments[code], _ = Department.objects.get_or_create(
                organisation=org, code=code, defaults={"name": name}
            )

        people = [
            ("admin", "Avery", "Admin", "super_admin", "ENG"),
            ("executive", "Elena", "Executive", "executive", "FIN"),
            ("hr", "Hana", "Rivers", "hr_manager", "HR"),
            ("it", "Ivan", "Tech", "it_admin", "ENG"),
            ("manager", "Morgan", "Manager", "department_manager", "ENG"),
            ("leader", "Lee", "Leader", "team_leader", "ENG"),
            ("employee", "Erin", "Employee", "employee", "ENG"),
            ("intern", "Iris", "Intern", "intern", "OPS"),
        ]
        employees = {}
        for index, (key, first, last, role_code, dept_code) in enumerate(people, start=1):
            email = f"{key}@bn2.prototype"
            user, _ = User.objects.update_or_create(
                username=email,
                defaults={
                    "email": email,
                    "first_name": first,
                    "last_name": last,
                    "role": roles[role_code],
                    "job_title": roles[role_code].name,
                    "is_active": True,
                },
            )
            user.set_password(demo_password)
            user.save()
            UserPreference.objects.get_or_create(user=user)
            employee, _ = Employee.objects.update_or_create(
                employee_number=f"PROT-{index:04d}",
                defaults={
                    "organisation": org,
                    "user": user,
                    "first_name": first,
                    "last_name": last,
                    "work_email": email,
                    "job_title": roles[role_code].name,
                    "department": departments[dept_code],
                    "employment_type": "intern" if role_code == "intern" else "permanent",
                    "status": "active",
                    "work_arrangement": "hybrid",
                    "hire_date": "2026-01-05",
                },
            )
            employees[key] = employee

        engineering = departments["ENG"]
        team, _ = Team.objects.get_or_create(
            department=engineering,
            code="ENG-CORE",
            defaults={"name": "Core Engineering"},
        )
        for key, role in [("manager", "lead"), ("leader", "member"), ("employee", "member"), ("intern", "member")]:
            TeamMembership.objects.update_or_create(
                team=team,
                employee=employees[key],
                defaults={
                    "membership_role": role,
                    "status": "active",
                    "effective_from": "2026-01-05",
                },
            )

        engineering.manager = employees["manager"]
        engineering.save(update_fields=["manager"])

        for code, name in [("annual", "Demo Annual Leave"), ("flex", "Demo Flexible Leave")]:
            LeaveType.objects.update_or_create(code=code, defaults={"name": name, "is_paid": True, "requires_approval": True})

        Notification.objects.get_or_create(
            user=employees["employee"].user,
            title="Prototype workspace ready",
            defaults={"message": "Your isolated BN2 Workforce demo workspace is ready.", "link": "/"},
        )

        self.stdout.write(self.style.SUCCESS("Seeded fictional prototype data and 8 demo accounts."))
