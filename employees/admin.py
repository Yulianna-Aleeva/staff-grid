from django.contrib import admin
from employees.models import Department, Employee


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "position", "department", "email", "phone")
    list_filter = ("department", "position")
    search_fields = ("full_name", "email", "phone")
    list_select_related = ("department",)
