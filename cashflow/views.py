from django.contrib import messages
from django.db.models import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import (
    CashFlowRecordForm,
    CategoryForm,
    OperationTypeForm,
    StatusForm,
    SubcategoryForm,
)
from .models import CashFlowRecord, Category, OperationType, Status, Subcategory


DIRECTORY_CONFIG = {
    'statuses': {
        'model': Status,
        'form': StatusForm,
        'title': 'статус',
        'title_plural': 'Статусы',
    },
    'types': {
        'model': OperationType,
        'form': OperationTypeForm,
        'title': 'тип операции',
        'title_plural': 'Типы операций',
    },
    'categories': {
        'model': Category,
        'form': CategoryForm,
        'title': 'категорию',
        'title_plural': 'Категории',
    },
    'subcategories': {
        'model': Subcategory,
        'form': SubcategoryForm,
        'title': 'подкатегорию',
        'title_plural': 'Подкатегории',
    },
}


def _get_directory_config(directory_name):
    return DIRECTORY_CONFIG.get(directory_name)


def record_list(request):
    records = CashFlowRecord.objects.select_related(
        'status', 'operation_type', 'category', 'subcategory'
    )

    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    status_id = request.GET.get('status')
    operation_type_id = request.GET.get('operation_type')
    category_id = request.GET.get('category')
    subcategory_id = request.GET.get('subcategory')

    if date_from:
        records = records.filter(date__gte=date_from)
    if date_to:
        records = records.filter(date__lte=date_to)
    if status_id:
        records = records.filter(status_id=status_id)
    if operation_type_id:
        records = records.filter(operation_type_id=operation_type_id)
    if category_id:
        records = records.filter(category_id=category_id)
    if subcategory_id:
        records = records.filter(subcategory_id=subcategory_id)

    total_income = sum(record.amount for record in records if record.operation_type.name.lower() == 'пополнение')
    total_expense = sum(record.amount for record in records if record.operation_type.name.lower() == 'списание')
    balance = total_income - total_expense

    context = {
        'records': records,
        'statuses': Status.objects.all(),
        'operation_types': OperationType.objects.all(),
        'categories': Category.objects.select_related('operation_type'),
        'subcategories': Subcategory.objects.select_related('category'),
        'filters': request.GET,
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
    }
    return render(request, 'cashflow/record_list.html', context)


def record_create(request):
    form = CashFlowRecordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Запись ДДС создана.')
        return redirect('cashflow:record_list')
    return render(request, 'cashflow/record_form.html', {'form': form, 'title': 'Новая запись ДДС'})


def record_update(request, pk):
    record = get_object_or_404(CashFlowRecord, pk=pk)
    form = CashFlowRecordForm(request.POST or None, instance=record)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Запись ДДС обновлена.')
        return redirect('cashflow:record_list')
    return render(request, 'cashflow/record_form.html', {'form': form, 'title': 'Редактирование записи'})


def record_delete(request, pk):
    record = get_object_or_404(CashFlowRecord, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Запись ДДС удалена.')
        return redirect('cashflow:record_list')
    return render(
        request,
        'cashflow/confirm_delete.html',
        {
            'object': record,
            'cancel_url': reverse('cashflow:record_list'),
            'title': 'Удаление записи ДДС',
        },
    )


def directory_list(request):
    context = {
        'statuses': Status.objects.all(),
        'operation_types': OperationType.objects.all(),
        'categories': Category.objects.select_related('operation_type'),
        'subcategories': Subcategory.objects.select_related('category', 'category__operation_type'),
    }
    return render(request, 'cashflow/directory_list.html', context)


def directory_create(request, directory_name):
    config = _get_directory_config(directory_name)
    if config is None:
        return redirect('cashflow:directory_list')

    form = config['form'](request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Справочник обновлён: добавлен новый {config["title"]}.')
        return redirect('cashflow:directory_list')

    return render(
        request,
        'cashflow/directory_form.html',
        {
            'form': form,
            'title': f'Добавить {config["title"]}',
        },
    )


def directory_update(request, directory_name, pk):
    config = _get_directory_config(directory_name)
    if config is None:
        return redirect('cashflow:directory_list')

    obj = get_object_or_404(config['model'], pk=pk)
    form = config['form'](request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Элемент справочника обновлён.')
        return redirect('cashflow:directory_list')

    return render(
        request,
        'cashflow/directory_form.html',
        {
            'form': form,
            'title': f'Редактировать {config["title"]}',
        },
    )


def directory_delete(request, directory_name, pk):
    config = _get_directory_config(directory_name)
    if config is None:
        return redirect('cashflow:directory_list')

    obj = get_object_or_404(config['model'], pk=pk)
    if request.method == 'POST':
        try:
            obj.delete()
            messages.success(request, 'Элемент справочника удалён.')
        except ProtectedError:
            messages.error(
                request,
                'Нельзя удалить элемент справочника, потому что он используется в записях или связанных справочниках.',
            )
        return redirect('cashflow:directory_list')

    return render(
        request,
        'cashflow/confirm_delete.html',
        {
            'object': obj,
            'cancel_url': reverse('cashflow:directory_list'),
            'title': 'Удаление элемента справочника',
        },
    )


def ajax_categories(request):
    operation_type_id = request.GET.get('type_id')
    categories = Category.objects.filter(operation_type_id=operation_type_id).order_by('name')
    return JsonResponse({'items': [{'id': item.id, 'name': item.name} for item in categories]})


def ajax_subcategories(request):
    category_id = request.GET.get('category_id')
    subcategories = Subcategory.objects.filter(category_id=category_id).order_by('name')
    return JsonResponse({'items': [{'id': item.id, 'name': item.name} for item in subcategories]})
