from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views
from .api import (
    CashFlowRecordViewSet,
    CategoryViewSet,
    OperationTypeViewSet,
    StatusViewSet,
    SubcategoryViewSet,
)

app_name = 'cashflow'

router = DefaultRouter()
router.register('records', CashFlowRecordViewSet, basename='api-records')
router.register('statuses', StatusViewSet, basename='api-statuses')
router.register('types', OperationTypeViewSet, basename='api-types')
router.register('categories', CategoryViewSet, basename='api-categories')
router.register('subcategories', SubcategoryViewSet, basename='api-subcategories')

urlpatterns = [
    path('', views.record_list, name='record_list'),
    path('records/create/', views.record_create, name='record_create'),
    path('records/<int:pk>/edit/', views.record_update, name='record_update'),
    path('records/<int:pk>/delete/', views.record_delete, name='record_delete'),
    path('directories/', views.directory_list, name='directory_list'),
    path('directories/<str:directory_name>/create/', views.directory_create, name='directory_create'),
    path('directories/<str:directory_name>/<int:pk>/edit/', views.directory_update, name='directory_update'),
    path('directories/<str:directory_name>/<int:pk>/delete/', views.directory_delete, name='directory_delete'),
    path('ajax/categories/', views.ajax_categories, name='ajax_categories'),
    path('ajax/subcategories/', views.ajax_subcategories, name='ajax_subcategories'),
    path('api/', include(router.urls)),
]
