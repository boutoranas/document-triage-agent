from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from triage.agent.graph import triage_agent
from triage.models import TriageResult
from .serializers import TriageResultSerializer

class TriageView(APIView):
    def post(self, request):
        user_message = request.data.get("message")
        if not user_message:
            return Response({"error":"Message is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        final_state = triage_agent.invoke({"message":user_message})
        final_state.pop("message")
        
        record = TriageResult.objects.create(
			original_message=user_message,
			**final_state
		)
        
        return Response(final_state, status=status.HTTP_201_CREATED)

class HistoryView(APIView):
    def get(self, request):
        history = TriageResult.objects.all().order_by('-created_at')

        message_type = request.query_params.get('message_type')
        needs_review = request.query_params.get('needs_review')

        if message_type:
            history = history.filter(message_type=message_type)
        if needs_review is not None:
            history = history.filter(needs_review=needs_review.lower() == 'true')

        serializer = TriageResultSerializer(history, many=True)
        return Response(serializer.data)
        
