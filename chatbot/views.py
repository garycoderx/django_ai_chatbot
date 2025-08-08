from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import ChatMessage
import openai
import os

openai.api_key = os.getenv("OPENAI_API_KEY")  # Environment variable

@login_required
def chatbot_page(request):
    messages = ChatMessage.objects.filter(user=request.user).order_by('-created_at')[:10]
    return render(request, 'chatbot.html', {'messages': messages})

@csrf_exempt
@login_required
def chat_api(request):
    if request.method == 'POST':
        user_input = request.POST.get('user_input', '')
        try:
            completion = openai.ChatCompletion.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": user_input}
                ]
            )
            response_text = completion.choices[0].message['content']

            ChatMessage.objects.create(
                user=request.user,
                user_input=user_input,
                ai_response=response_text
            )

            return JsonResponse({'response': response_text})
        except Exception as e:
            return JsonResponse({'response': str(e)}, status=500)
