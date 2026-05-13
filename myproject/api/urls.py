from django.urls import path
from .views import TriageView, HistoryView

urlpatterns = [
    path('triage/', TriageView.as_view(), name='triage_submit'),
    
    path('triage/history/', HistoryView.as_view(), name='triage_history'),
]