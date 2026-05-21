from django.db import models


class ChatbotSettings(models.Model):
    name = models.CharField(max_length=80, default='Default assistant')
    system_prompt = models.TextField(
        default=(
            'You are UrbanCart Assistant, a concise customer support chatbot for an ecommerce website. '
            'Help users with products, carts, checkout, returns, shipping, and account questions. '
            'Be friendly, accurate, and clear when you do not know something.'
        )
    )
    welcome_message = models.CharField(
        max_length=240,
        default='Hi. I am UrbanCart Assistant. How can I help today?',
    )
    model = models.CharField(max_length=80, default='gpt-5.2')
    max_history_messages = models.PositiveSmallIntegerField(default=12)
    max_output_tokens = models.PositiveSmallIntegerField(default=700)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Chatbot setting'
        verbose_name_plural = 'Chatbot settings'

    def __str__(self):
        return self.name
