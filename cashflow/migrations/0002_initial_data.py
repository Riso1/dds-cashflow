from decimal import Decimal

from django.db import migrations
from django.utils import timezone


def create_initial_data(apps, schema_editor):
    Status = apps.get_model('cashflow', 'Status')
    OperationType = apps.get_model('cashflow', 'OperationType')
    Category = apps.get_model('cashflow', 'Category')
    Subcategory = apps.get_model('cashflow', 'Subcategory')
    CashFlowRecord = apps.get_model('cashflow', 'CashFlowRecord')

    business, _ = Status.objects.get_or_create(name='Бизнес')
    personal, _ = Status.objects.get_or_create(name='Личное')
    tax, _ = Status.objects.get_or_create(name='Налог')

    income, _ = OperationType.objects.get_or_create(name='Пополнение')
    expense, _ = OperationType.objects.get_or_create(name='Списание')

    infrastructure, _ = Category.objects.get_or_create(name='Инфраструктура', operation_type=expense)
    marketing, _ = Category.objects.get_or_create(name='Маркетинг', operation_type=expense)
    sales, _ = Category.objects.get_or_create(name='Продажи', operation_type=income)

    vps, _ = Subcategory.objects.get_or_create(name='VPS', category=infrastructure)
    Subcategory.objects.get_or_create(name='Proxy', category=infrastructure)
    farpost, _ = Subcategory.objects.get_or_create(name='Farpost', category=marketing)
    Subcategory.objects.get_or_create(name='Avito', category=marketing)
    website, _ = Subcategory.objects.get_or_create(name='Сайт', category=sales)

    CashFlowRecord.objects.get_or_create(
        date=timezone.localdate(),
        status=business,
        operation_type=expense,
        category=infrastructure,
        subcategory=vps,
        amount=Decimal('1500.00'),
        comment='Оплата VPS',
    )
    CashFlowRecord.objects.get_or_create(
        date=timezone.localdate(),
        status=business,
        operation_type=expense,
        category=marketing,
        subcategory=farpost,
        amount=Decimal('2500.00'),
        comment='Размещение рекламы',
    )
    CashFlowRecord.objects.get_or_create(
        date=timezone.localdate(),
        status=personal,
        operation_type=income,
        category=sales,
        subcategory=website,
        amount=Decimal('30000.00'),
        comment='Оплата проекта',
    )


def remove_initial_data(apps, schema_editor):
    # Тестовые данные можно оставить при откате миграции без вреда для структуры БД.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('cashflow', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_initial_data, remove_initial_data),
    ]
