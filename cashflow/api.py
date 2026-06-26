from rest_framework import viewsets

from .models import CashFlowRecord, Category, OperationType, Status, Subcategory
from .serializers import (
    CashFlowRecordSerializer,
    CategorySerializer,
    OperationTypeSerializer,
    StatusSerializer,
    SubcategorySerializer,
)


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer


class OperationTypeViewSet(viewsets.ModelViewSet):
    queryset = OperationType.objects.all()
    serializer_class = OperationTypeSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.select_related('operation_type')
    serializer_class = CategorySerializer


class SubcategoryViewSet(viewsets.ModelViewSet):
    queryset = Subcategory.objects.select_related('category')
    serializer_class = SubcategorySerializer


class CashFlowRecordViewSet(viewsets.ModelViewSet):
    queryset = CashFlowRecord.objects.select_related(
        'status', 'operation_type', 'category', 'subcategory'
    )
    serializer_class = CashFlowRecordSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params

        if params.get('date_from'):
            queryset = queryset.filter(date__gte=params['date_from'])
        if params.get('date_to'):
            queryset = queryset.filter(date__lte=params['date_to'])
        if params.get('status'):
            queryset = queryset.filter(status_id=params['status'])
        if params.get('operation_type'):
            queryset = queryset.filter(operation_type_id=params['operation_type'])
        if params.get('category'):
            queryset = queryset.filter(category_id=params['category'])
        if params.get('subcategory'):
            queryset = queryset.filter(subcategory_id=params['subcategory'])

        return queryset
