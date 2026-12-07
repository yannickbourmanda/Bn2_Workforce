from rest_framework import serializers

from accounts.models import User
from organisation.models import TeamMembership

from .models import Employee, Employment


class ManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ["id", "full_name", "job_title"]


class EmploymentSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = Employment
        fields = [
            "id",
            "job_title",
            "department",
            "department_name",
            "employment_type",
            "status",
            "start_date",
            "end_date",
            "manager",
        ]


class EmployeeListSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    team_name = serializers.SerializerMethodField()
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, default=None)
    initials = serializers.CharField(read_only=True)
    profile_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = [
            "id",
            "employee_number",
            "first_name",
            "last_name",
            "full_name",
            "preferred_name",
            "initials",
            "profile_image_url",
            "job_title",
            "work_email",
            "department",
            "department_name",
            "team_name",
            "manager",
            "manager_name",
            "employment_type",
            "status",
            "work_arrangement",
            "location",
            "hire_date",
        ]

    def get_team_name(self, obj):
        team = obj.current_team
        return team.name if team else None

    def get_profile_image_url(self, obj):
        user = getattr(obj, "user", None)
        if user is None:
            return None
        if user.avatar_url:
            return user.avatar_url
        return f"/auth/users/{user.pk}/avatar" if user.avatar else None


class EmployeeDetailSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    initials = serializers.CharField(read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, default=None)
    team = serializers.SerializerMethodField()
    employments = EmploymentSerializer(many=True, read_only=True)
    sensitive_visible = serializers.SerializerMethodField()
    profile_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = [
            "id",
            "employee_number",
            "first_name",
            "last_name",
            "preferred_name",
            "full_name",
            "initials",
            "profile_image_url",
            "work_email",
            "personal_email",
            "phone",
            "date_of_birth",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "job_title",
            "department",
            "department_name",
            "manager",
            "manager_name",
            "team",
            "employment_type",
            "status",
            "work_arrangement",
            "location",
            "hire_date",
            "end_date",
            "employments",
            "sensitive_visible",
            "created_at",
            "updated_at",
        ]

    def get_team(self, obj):
        team = obj.current_team
        if team is None:
            return None
        membership = obj.team_memberships.filter(team=team, status="active").first()
        return {
            "id": team.id,
            "name": team.name,
            "department": team.department_id,
            "membership_role": membership.membership_role if membership else None,
        }

    def get_profile_image_url(self, obj):
        user = getattr(obj, "user", None)
        if user is None:
            return None
        if user.avatar_url:
            return user.avatar_url
        return f"/auth/users/{user.pk}/avatar" if user.avatar else None

    def get_sensitive_visible(self, obj):
        user = self.context.get("request").user if self.context.get("request") else None
        from platform_ops.scoping import may_view_sensitive

        return bool(user and may_view_sensitive(user, obj))

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not data.get("sensitive_visible"):
            for field in (
                "personal_email",
                "phone",
                "date_of_birth",
                "address",
                "emergency_contact_name",
                "emergency_contact_phone",
            ):
                data[field] = None
        return data


class EmployeeWriteSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False, allow_null=True)

    class Meta:
        model = Employee
        fields = [
            "employee_number",
            "user",
            "first_name",
            "last_name",
            "preferred_name",
            "work_email",
            "personal_email",
            "phone",
            "date_of_birth",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "job_title",
            "department",
            "manager",
            "employment_type",
            "status",
            "work_arrangement",
            "location",
            "hire_date",
            "end_date",
            "organisation",
        ]
        read_only_fields = ["status"]

    def validate(self, attrs):
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        hire_date = attrs.get("hire_date", getattr(self.instance, "hire_date", None))
        if end_date and hire_date and end_date < hire_date:
            raise serializers.ValidationError({"end_date": "End date cannot be before the hire date."})
        organisation = attrs.get("organisation", getattr(self.instance, "organisation", None))
        department = attrs.get("department", getattr(self.instance, "department", None))
        if department and organisation and department.organisation_id != organisation.pk:
            raise serializers.ValidationError({"department": "Department must belong to the selected organisation."})
        if self.instance and department and department.pk != self.instance.department_id:
            if self.instance.team_memberships.filter(status="active").exclude(team__department=department).exists():
                raise serializers.ValidationError(
                    {"department": "End active team memberships before changing the employee's department."}
                )
            if self.instance.managed_departments.exclude(pk=department.pk).exists():
                raise serializers.ValidationError(
                    {"department": "Reassign managed departments before moving this department manager."}
                )

        manager = attrs.get("manager", getattr(self.instance, "manager", None))
        if manager:
            if self.instance and manager.pk == self.instance.pk:
                raise serializers.ValidationError({"manager": "An employee cannot report to themselves."})
            if organisation and manager.organisation_id != organisation.pk:
                raise serializers.ValidationError({"manager": "Manager must belong to the same organisation."})
            if manager.status == "archived":
                raise serializers.ValidationError({"manager": "An archived employee cannot be a manager."})
            seen = set()
            ancestor = manager
            while ancestor:
                if ancestor.pk in seen or (self.instance and ancestor.pk == self.instance.pk):
                    raise serializers.ValidationError({"manager": "This reporting relationship would create a cycle."})
                seen.add(ancestor.pk)
                ancestor = ancestor.manager

        return attrs
