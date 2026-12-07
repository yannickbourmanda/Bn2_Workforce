from rest_framework import serializers

from employees.models import Employee

from .models import Department, Organisation, Team, TeamMembership


class OrganisationSerializer(serializers.ModelSerializer):
    employee_count = serializers.SerializerMethodField()

    class Meta:
        model = Organisation
        fields = [
            "id",
            "name",
            "legal_name",
            "country",
            "timezone",
            "currency",
            "is_demo",
            "employee_count",
        ]

    def get_employee_count(self, obj):
        return obj.employees.exclude(status="archived").count()


class DepartmentSerializer(serializers.ModelSerializer):
    manager_name = serializers.SerializerMethodField()
    headcount = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = [
            "id",
            "organisation",
            "name",
            "code",
            "description",
            "parent",
            "manager",
            "manager_name",
            "status",
            "headcount",
        ]

    def get_manager_name(self, obj):
        return obj.manager.full_name if obj.manager_id else None

    def get_headcount(self, obj):
        return obj.employees.exclude(status="archived").count()

    def validate(self, attrs):
        organisation = attrs.get("organisation", getattr(self.instance, "organisation", None))
        parent = attrs.get("parent", getattr(self.instance, "parent", None))
        manager = attrs.get("manager", getattr(self.instance, "manager", None))
        if parent:
            if self.instance and parent.pk == self.instance.pk:
                raise serializers.ValidationError({"parent": "A department cannot be its own parent."})
            if organisation and parent.organisation_id != organisation.pk:
                raise serializers.ValidationError({"parent": "Parent must belong to the same organisation."})
            ancestor = parent
            seen = set()
            while ancestor:
                if ancestor.pk in seen or (self.instance and ancestor.pk == self.instance.pk):
                    raise serializers.ValidationError({"parent": "This hierarchy would create a cycle."})
                seen.add(ancestor.pk)
                ancestor = ancestor.parent
        if manager and organisation and manager.organisation_id != organisation.pk:
            raise serializers.ValidationError({"manager": "Manager must belong to the same organisation."})
        department_id = self.instance.pk if self.instance else None
        if department_id is not None and manager and manager.department_id != department_id:
            raise serializers.ValidationError({"manager": "Department manager must be assigned to this department."})
        return attrs


class TeamMembershipSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_number = serializers.CharField(source="employee.employee_number", read_only=True)

    class Meta:
        model = TeamMembership
        fields = [
            "id",
            "team",
            "employee",
            "employee_name",
            "employee_number",
            "membership_role",
            "status",
            "effective_from",
            "effective_to",
        ]


class TeamSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    lead = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    memberships = serializers.SerializerMethodField()

    class Meta:
        model = Team
        fields = [
            "id",
            "department",
            "department_name",
            "name",
            "code",
            "description",
            "status",
            "effective_from",
            "effective_to",
            "lead",
            "member_count",
            "memberships",
        ]

    def get_lead(self, obj):
        lead = obj.active_lead
        if not lead:
            return None
        from platform_ops.scoping import may_view_employee

        user = self.context.get("request").user if self.context.get("request") else None
        return lead.employee.full_name if user and may_view_employee(user, lead.employee) else None

    def get_member_count(self, obj):
        from platform_ops.scoping import employee_scope

        user = self.context.get("request").user if self.context.get("request") else None
        employee_ids = employee_scope(user, Employee.objects.all()).values("pk") if user else []
        return obj.memberships.filter(status="active", employee_id__in=employee_ids).count()

    def get_memberships(self, obj):
        from platform_ops.scoping import employee_scope

        user = self.context.get("request").user if self.context.get("request") else None
        employee_ids = employee_scope(user, Employee.objects.all()).values("pk") if user else []
        memberships = obj.memberships.filter(employee_id__in=employee_ids).select_related("employee")
        return TeamMembershipSerializer(memberships, many=True, context=self.context).data


class MembershipWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeamMembership
        fields = ["team", "employee", "membership_role", "status", "effective_from", "effective_to"]

    def validate(self, attrs):
        effective_from = attrs.get("effective_from", getattr(self.instance, "effective_from", None))
        effective_to = attrs.get("effective_to", getattr(self.instance, "effective_to", None))
        if effective_to and effective_from and effective_to < effective_from:
            raise serializers.ValidationError({"effective_to": "End date must be after the start date."})
        team = attrs.get("team", getattr(self.instance, "team", None))
        employee = attrs.get("employee", getattr(self.instance, "employee", None))
        membership_role = attrs.get("membership_role", getattr(self.instance, "membership_role", "member"))
        member_status = attrs.get("status", getattr(self.instance, "status", "active"))
        if membership_role == "lead" and member_status == "active":
            existing = TeamMembership.objects.filter(
                team=team, status="active", membership_role="lead"
            )
            if self.instance:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise serializers.ValidationError({"membership_role": "This team already has an active lead."})
        if employee is None or team is None:
            raise serializers.ValidationError({"employee": "An employee and team are required."})
        if employee.department_id != team.department_id:
            raise serializers.ValidationError({"team": "Team and employee must belong to the same department."})
        if employee.status == "archived" and member_status != "ended":
            raise serializers.ValidationError({"employee": "Archived employees cannot have an active membership."})
        return attrs
