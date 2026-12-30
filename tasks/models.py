from django.db import models
from django.utils import timezone
from django.db.models.signals import post_delete
from django.dispatch import receiver


class Task(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        ACTIVE = "active", "В работе"
        DONE = "done", "Завершена"

    title = models.CharField(
        max_length=255,
        verbose_name="Название",
    )
    description = models.TextField(
        blank=True,
        default="",
        verbose_name="Описание",
    )
    department = models.ForeignKey(
        "employees.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="department_tasks",
        verbose_name="Отдел",
    )
    parent_task = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subtasks",
        verbose_name="Надзадача",
    )
    assignee = models.ForeignKey(
        "employees.Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tasks",
        verbose_name="Исполнитель",
    )
    deadline = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Срок",
    )
    is_important = models.BooleanField(
        default=False,
        verbose_name="Важно",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Создан",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Обновлён",
    )
    status_changed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Изменён",
    )

    class Meta:
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"
        ordering = [models.F("deadline").asc(nulls_last=True), "-created_at"]

    def __str__(self) -> str:
        return self.title

    @property
    def subtasks_progress(self) -> str | None:
        total = self.subtasks.count()
        if total == 0:
            return None
        completed = self.subtasks.filter(status=self.Status.DONE).count()
        return f"{completed}/{total}"

    @property
    def completion_percentage(self) -> int | None:
        total = self.subtasks.count()
        if total == 0:
            return None
        completed = self.subtasks.filter(status=self.Status.DONE).count()
        return round((completed / total) * 100)

    def recalculate_status_from_subtasks(self) -> None:
        statuses = set(self.subtasks.values_list("status", flat=True))
        if not statuses:
            return

        if statuses == {self.Status.NEW}:
            new_status = self.Status.NEW
        elif statuses == {self.Status.DONE}:
            new_status = self.Status.DONE
        else:
            new_status = self.Status.ACTIVE

        if self.status != new_status:
            self.status = new_status
            self.status_changed_at = timezone.now()
            self.save(update_fields=["status", "status_changed_at", "updated_at"])

    def save(self, *args, **kwargs) -> None:
        is_new = self._state.adding
        old_status = None
        old_parent_id = None

        if not is_new:
            old_data = (
                Task.objects.filter(pk=self.pk)
                .values("status", "parent_task_id")
                .first()
            )
            if old_data:
                old_status = old_data["status"]
                old_parent_id = old_data["parent_task_id"]

        if is_new and self.status != self.Status.NEW:
            self.status_changed_at = timezone.now()
        elif not is_new and old_status is not None and old_status != self.status:
            self.status_changed_at = timezone.now()

        super().save(*args, **kwargs)

        if is_new or old_status != self.status or old_parent_id != self.parent_task_id:
            if self.parent_task:
                self.parent_task.recalculate_status_from_subtasks()
            if old_parent_id and old_parent_id != self.parent_task_id:
                old_parent = Task.objects.filter(pk=old_parent_id).first()
                if old_parent:
                    old_parent.recalculate_status_from_subtasks()


@receiver(post_delete, sender=Task)
def recalculate_parent_on_delete(sender, instance: Task, **kwargs) -> None:
    if instance.parent_task_id:
        parent = Task.objects.filter(pk=instance.parent_task_id).first()
        if parent:
            parent.recalculate_status_from_subtasks()
