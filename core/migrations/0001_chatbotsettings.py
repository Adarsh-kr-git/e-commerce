from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='ChatbotSettings',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(default='Default assistant', max_length=80)),
                ('system_prompt', models.TextField(default='You are UrbanCart Assistant, a concise customer support chatbot for an ecommerce website. Help users with products, carts, checkout, returns, shipping, and account questions. Be friendly, accurate, and clear when you do not know something.')),
                ('welcome_message', models.CharField(default='Hi. I am UrbanCart Assistant. How can I help today?', max_length=240)),
                ('model', models.CharField(default='gpt-5.2', max_length=80)),
                ('max_history_messages', models.PositiveSmallIntegerField(default=12)),
                ('max_output_tokens', models.PositiveSmallIntegerField(default=700)),
                ('is_active', models.BooleanField(default=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Chatbot setting',
                'verbose_name_plural': 'Chatbot settings',
            },
        ),
    ]
