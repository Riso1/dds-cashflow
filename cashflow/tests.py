from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import CashFlowRecord, Category, OperationType, Status, Subcategory


class CashFlowRecordValidationTests(TestCase):
    def setUp(self):
        self.status, _ = Status.objects.get_or_create(name='Тестовый статус')
        self.income, _ = OperationType.objects.get_or_create(name='Тестовое пополнение')
        self.expense, _ = OperationType.objects.get_or_create(name='Тестовое списание')
        self.sales, _ = Category.objects.get_or_create(
            name='Тестовые продажи',
            operation_type=self.income,
        )
        self.marketing, _ = Category.objects.get_or_create(
            name='Тестовый маркетинг',
            operation_type=self.expense,
        )
        self.website, _ = Subcategory.objects.get_or_create(
            name='Тестовый сайт',
            category=self.sales,
        )
        self.avito, _ = Subcategory.objects.get_or_create(
            name='Тестовое Avito',
            category=self.marketing,
        )

    def test_record_requires_category_from_selected_type(self):
        record = CashFlowRecord(
            status=self.status,
            operation_type=self.income,
            category=self.marketing,
            subcategory=self.avito,
            amount=Decimal('1000.00'),
        )

        with self.assertRaises(ValidationError):
            record.full_clean()

    def test_record_requires_subcategory_from_selected_category(self):
        record = CashFlowRecord(
            status=self.status,
            operation_type=self.income,
            category=self.sales,
            subcategory=self.avito,
            amount=Decimal('1000.00'),
        )

        with self.assertRaises(ValidationError):
            record.full_clean()

    def test_valid_record_can_be_saved(self):
        record = CashFlowRecord.objects.create(
            status=self.status,
            operation_type=self.income,
            category=self.sales,
            subcategory=self.website,
            amount=Decimal('1000.00'),
            comment='Тестовая запись',
        )

        self.assertTrue(CashFlowRecord.objects.filter(pk=record.pk).exists())
        self.assertEqual(record.comment, 'Тестовая запись')


class CashFlowViewsTests(TestCase):
    def test_record_list_page_is_available(self):
        response = self.client.get(reverse('cashflow:record_list'))
        self.assertEqual(response.status_code, 200)
