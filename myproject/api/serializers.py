from rest_framework import serializers
from triage.models import TriageResult

class TriageResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = TriageResult
        # Include all fields from the model for the history view
        fields = '__all__'