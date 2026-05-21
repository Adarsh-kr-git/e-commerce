from django.contrib import messages
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
import json
import os
import urllib.error
import urllib.request

from .models import ChatbotSettings
from products.models import Category, Product


def home(request):
    return render(request, 'pages/home.html', {
        'featured_products': Product.objects.filter(is_active=True, featured=True)[:8],
        'flash_products': Product.objects.filter(is_active=True, flash_sale=True)[:4],
        'categories': Category.objects.filter(is_active=True)[:6],
    })


def about(request):
    return render(request, 'pages/about.html')


def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Thanks for reaching out. This demo stores no contact messages yet.')
        return redirect('contact')
    return render(request, 'pages/contact.html')


def newsletter(request):
    if request.method == 'POST':
        messages.success(request, 'You are subscribed to the demo newsletter.')
    return redirect('home')


def service_worker(request):
    content = (settings.BASE_DIR / 'static' / 'ai-chatbot' / 'sw.js').read_text(encoding='utf-8')
    return HttpResponse(content, content_type='application/javascript')


def get_chatbot_settings():
    active = ChatbotSettings.objects.filter(is_active=True).order_by('-updated_at').first()
    if active:
        return active
    return ChatbotSettings(
        system_prompt=os.environ.get(
            'CHATBOT_SYSTEM_PROMPT',
            'You are UrbanCart Assistant, a concise customer support chatbot for an ecommerce website.',
        ),
        model=os.environ.get('OPENAI_CHATBOT_MODEL', 'gpt-5.2'),
        max_history_messages=12,
        max_output_tokens=700,
    )


def client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', 'unknown')


def rate_limit_key(request):
    session_key = request.session.session_key
    if not session_key:
        request.session.save()
        session_key = request.session.session_key
    return f"chatbot-rate:{client_ip(request)}:{session_key}"


def rate_limited(request, limit=25, window=3600):
    key = rate_limit_key(request)
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, window)
    return False


def sanitize_history(history, max_messages):
    clean = []
    for item in history[-max_messages:]:
        role = item.get('role')
        content = str(item.get('content', '')).strip()
        if role in {'user', 'assistant'} and content:
            clean.append({'role': role, 'content': content[:4000]})
    return clean


def call_openai_responses(payload, bot_settings):
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        raise RuntimeError('OPENAI_API_KEY is not configured on the server.')

    body = json.dumps({
        'model': os.environ.get('OPENAI_CHATBOT_MODEL', bot_settings.model),
        'instructions': bot_settings.system_prompt,
        'input': payload,
        'max_output_tokens': bot_settings.max_output_tokens,
        'reasoning': {'effort': 'low'},
    }).encode('utf-8')

    request = urllib.request.Request(
        'https://api.openai.com/v1/responses',
        data=body,
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        },
        method='POST',
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        data = json.loads(response.read().decode('utf-8'))
    return data.get('output_text') or extract_response_text(data)


def extract_response_text(data):
    chunks = []
    for output in data.get('output', []):
        for content in output.get('content', []):
            if content.get('type') in {'output_text', 'text'} and content.get('text'):
                chunks.append(content['text'])
    return '\n'.join(chunks).strip()


@require_POST
@csrf_protect
def chatbot_message(request):
    if rate_limited(request):
        return JsonResponse({'error': 'Too many chatbot requests. Please wait a while and try again.'}, status=429)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON request.'}, status=400)

    message = str(data.get('message', '')).strip()
    if not message:
        return JsonResponse({'error': 'Message is required.'}, status=400)

    bot_settings = get_chatbot_settings()
    history = sanitize_history(data.get('history', []), bot_settings.max_history_messages)
    language = str(data.get('language', 'Auto')).strip()[:40]
    file_context = str(data.get('file_context', '')).strip()[:12000]

    input_messages = history + [{
        'role': 'user',
        'content': (
            f'Preferred response language: {language}\n'
            f'Uploaded file context, if relevant:\n{file_context or "None"}\n\n'
            f'User message:\n{message}'
        ),
    }]

    try:
        reply = call_openai_responses(input_messages, bot_settings)
    except RuntimeError as error:
        return JsonResponse({'error': str(error)}, status=500)
    except urllib.error.HTTPError as error:
        detail = error.read().decode('utf-8', errors='ignore')
        return JsonResponse({'error': 'AI provider request failed.', 'detail': detail[:500]}, status=502)
    except Exception:
        return JsonResponse({'error': 'The chatbot service is temporarily unavailable.'}, status=503)

    return JsonResponse({'reply': reply or 'I could not generate a response. Please try again.'})
