from django.contrib import admin

from .models import CashFlowRecord, Category, OperationType, Status, Subcategory


@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(OperationType)
class OperationTypeAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'operation_type')
    list_filter = ('operation_type',)
    search_fields = ('name',)


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category__operation_type', 'category')
    search_fields = ('name',)


@admin.register(CashFlowRecord)
class CashFlowRecordAdmin(admin.ModelAdmin):
    list_display = ('date', 'status', 'operation_type', 'category', 'subcategory', 'amount')
    list_filter = ('date', 'status', 'operation_type', 'category', 'subcategory')
    search_fields = ('comment',)
    autocomplete_fields = ('status', 'operation_type', 'category', 'subcategory')
