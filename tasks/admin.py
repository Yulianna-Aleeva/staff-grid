from django.contrib import admin
from tasks.models import Task


class SubtaskInline(admin.TabularInline):
    model = Task
    fk_name = "parent_task"
    fields = ("title", "assignee", "status", "is_important", "deadline")
    extra = 0
    show_change_link = True
    classes = ("collapse",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "department",
        "assignee",
        "status",
        "is_important",
        "deadline",
        "subtasks_progress",
    )
    list_filter = ("status", "is_important", "department")
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at", "status_changed_at")
    list_select_related = ("department", "assignee", "parent_task")
    inlines = (SubtaskInline,)
