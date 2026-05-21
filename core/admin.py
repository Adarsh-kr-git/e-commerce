from django.contrib import admin

from .models import ChatbotSettings


@admin.register(ChatbotSettings)
class ChatbotSettingsAdmin(admin.ModelAdmin):
    list_display = ('name', 'model', 'is_active', 'updated_at')
    list_filter = ('is_active', 'model')
    search_fields = ('name', 'system_prompt')
