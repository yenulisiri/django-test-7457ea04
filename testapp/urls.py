from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.CalculatorAPIView.as_view(), name='calculator'),
    path('history/', views.CalculationHistoryAPIView.as_view(), name='calculation-history'),
    path('history/<int:pk>/', views.CalculationDetailAPIView.as_view(), name='calculation-detail'),
]