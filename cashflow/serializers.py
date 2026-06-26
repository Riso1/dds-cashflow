from rest_framework import serializers

from .models import CashFlowRecord, Category, OperationType, Status, Subcategory


class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = ('id', 'name')


class OperationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperationType
        fields = ('id', 'name')


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'operation_type')


class SubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Subcategory
        fields = ('id', 'name', 'category')


class CashFlowRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashFlowRecord
        fields = (
            'id',
            'date',
            'status',
            'operation_type',
            'category',
            'subcategory',
            'amount',
            'comment',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('created_at', 'updated_at')

    def validate(self, attrs):
        instance = self.instance
        operation_type = attrs.get('operation_type') or getattr(instance, 'operation_type', None)
        category = attrs.get('category') or getattr(instance, 'category', None)
        subcategory = attrs.get('subcategory') or getattr(instance, 'subcategory', None)
        amount = attrs['amount'] if 'amount' in attrs else getattr(instance, 'amount', None)

        errors = {}
        if amount is not None and amount <= 0:
            errors['amount'] = 'Сумма должна быть больше нуля.'
        if operation_type and category and category.operation_type_id != operation_type.id:
            errors['category'] = 'Категория не относится к выбранному типу операции.'
        if category and subcategory and subcategory.category_id != category.id:
            errors['subcategory'] = 'Подкатегория не относится к выбранной категории.'

        if errors:
            raise serializers.ValidationError(errors)
        return attrs
