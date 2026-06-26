from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class NamedModel(models.Model):
    """Базовая модель для справочников с уникальным названием."""

    name = models.CharField('Название', max_length=120, unique=True)

    class Meta:
        abstract = True
        ordering = ('name',)

    def __str__(self):
        return self.name


class Status(NamedModel):
    class Meta(NamedModel.Meta):
        verbose_name = 'Статус'
        verbose_name_plural = 'Статусы'


class OperationType(NamedModel):
    class Meta(NamedModel.Meta):
        verbose_name = 'Тип операции'
        verbose_name_plural = 'Типы операций'


class Category(models.Model):
    name = models.CharField('Название', max_length=120)
    operation_type = models.ForeignKey(
        OperationType,
        on_delete=models.PROTECT,
        related_name='categories',
        verbose_name='Тип операции',
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ('operation_type__name', 'name')
        constraints = [
            models.UniqueConstraint(fields=('name', 'operation_type'), name='unique_category_for_type')
        ]

    def __str__(self):
        return f'{self.name} ({self.operation_type})'


class Subcategory(models.Model):
    name = models.CharField('Название', max_length=120)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='subcategories',
        verbose_name='Категория',
    )

    class Meta:
        verbose_name = 'Подкатегория'
        verbose_name_plural = 'Подкатегории'
        ordering = ('category__operation_type__name', 'category__name', 'name')
        constraints = [
            models.UniqueConstraint(fields=('name', 'category'), name='unique_subcategory_for_category')
        ]

    def __str__(self):
        return f'{self.name} ({self.category.name})'


class CashFlowRecord(models.Model):
    date = models.DateField('Дата записи', default=timezone.localdate)
    status = models.ForeignKey(
        Status,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Статус',
    )
    operation_type = models.ForeignKey(
        OperationType,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Тип',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Категория',
    )
    subcategory = models.ForeignKey(
        Subcategory,
        on_delete=models.PROTECT,
        related_name='records',
        verbose_name='Подкатегория',
    )
    amount = models.DecimalField('Сумма, ₽', max_digits=12, decimal_places=2)
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Запись ДДС'
        verbose_name_plural = 'Записи ДДС'
        ordering = ('-date', '-id')

    def __str__(self):
        return f'{self.date}: {self.operation_type} — {self.amount} ₽'

    def clean(self):
        errors = {}

        if self.amount is not None and self.amount <= Decimal('0'):
            errors['amount'] = 'Сумма должна быть больше нуля.'

        if self.category_id and self.operation_type_id:
            if self.category.operation_type_id != self.operation_type_id:
                errors['category'] = 'Категория не относится к выбранному типу операции.'

        if self.subcategory_id and self.category_id:
            if self.subcategory.category_id != self.category_id:
                errors['subcategory'] = 'Подкатегория не относится к выбранной категории.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
