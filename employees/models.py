from django.db import models
from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r"^\+?\d{10,15}$",
    message="Формат: +7XXXXXXXXXX",
)


class Department(models.Model):
    name = models.CharField(
        max_length=255,
        unique=True,
        verbose_name="Название отдела",
    )

    class Meta:
        verbose_name = "Отдел"
        verbose_name_plural = "Отделы"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Employee(models.Model):
    full_name = models.CharField(
        max_length=255,
        verbose_name="ФИО",
    )
    position = models.CharField(
        max_length=255,
        verbose_name="Должность",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
        verbose_name="Отдел",
    )
    email = models.EmailField(
        unique=True,
        blank=True,
        null=True,
        verbose_name="Почта",
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default="",
        validators=[phone_validator],
        verbose_name="Телефон",
    )

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["full_name"]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.position})"
