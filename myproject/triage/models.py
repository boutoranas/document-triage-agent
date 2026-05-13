from django.db import models

class TriageResult(models.Model):
	message_type = models.CharField(max_length=255, null=True)
	product = models.CharField(max_length=255, null=True)
	quantity = models.CharField(max_length=255, null=True)
	destination = models.CharField(max_length=255, null=True)
	timeline = models.CharField(max_length=255, null=True)
	confidence = models.CharField(max_length=255, null=True)
	needs_review = models.BooleanField(default=False)
	original_message = models.TextField()
	created_at = models.DateTimeField(auto_now=True)
 
	def __str__(self):
			return f"{self.message_type or 'Unknown'} - {self.created_at.date()}"