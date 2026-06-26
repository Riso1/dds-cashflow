from django import forms

from .models import CashFlowRecord, Category, OperationType, Status, Subcategory


class BootstrapFormMixin:
    """Добавляет Bootstrap-классы всем полям формы."""

    def _apply_bootstrap_classes(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault('class', 'form-select')
            else:
                widget.attrs.setdefault('class', 'form-control')


class CashFlowRecordForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = CashFlowRecord
        fields = ('date', 'status', 'operation_type', 'category', 'subcategory', 'amount', 'comment')
        widgets = {
            'date': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'amount': forms.NumberInput(attrs={'min': '0.01', 'step': '0.01'}),
            'comment': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()

        self.fields['operation_type'].empty_label = 'Выберите тип'
        self.fields['category'].empty_label = 'Выберите категорию'
        self.fields['subcategory'].empty_label = 'Выберите подкатегорию'
        self.fields['status'].empty_label = 'Выберите статус'

        operation_type_id = self._get_selected_value('operation_type')
        category_id = self._get_selected_value('category')

        self.fields['category'].queryset = Category.objects.none()
        self.fields['subcategory'].queryset = Subcategory.objects.none()

        if operation_type_id:
            self.fields['category'].queryset = Category.objects.filter(
                operation_type_id=operation_type_id
            ).order_by('name')
        elif self.instance.pk and self.instance.operation_type_id:
            self.fields['category'].queryset = Category.objects.filter(
                operation_type_id=self.instance.operation_type_id
            ).order_by('name')

        if category_id:
            self.fields['subcategory'].queryset = Subcategory.objects.filter(
                category_id=category_id
            ).order_by('name')
        elif self.instance.pk and self.instance.category_id:
            self.fields['subcategory'].queryset = Subcategory.objects.filter(
                category_id=self.instance.category_id
            ).order_by('name')

    def _get_selected_value(self, field_name):
        if self.is_bound:
            return self.data.get(field_name)
        return getattr(self.instance, f'{field_name}_id', None)


class StatusForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Status
        fields = ('name',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()


class OperationTypeForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = OperationType
        fields = ('name',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()


class CategoryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'operation_type')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()
        self.fields['operation_type'].empty_label = 'Выберите тип операции'


class SubcategoryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Subcategory
        fields = ('name', 'category')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap_classes()
        self.fields['category'].empty_label = 'Выберите категорию'
