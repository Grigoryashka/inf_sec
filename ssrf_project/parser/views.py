import socket
import ipaddress
import os
from urllib.parse import urlparse
from django.http import JsonResponse,  FileResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
import requests


def index(request):
    return render(request, 'index.html')


@csrf_exempt
def parse_url(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    url = request.POST.get('url', '').strip()

    # 1. Базовая проверка протокола
    if not url.startswith('http://') and not url.startswith('https://'):
        return JsonResponse({'error': 'Only HTTP/HTTPS allowed'}, status=400)

    # === ФИКС SSRF ===
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname

        if not hostname:
            return JsonResponse({'error': 'Invalid URL: no hostname'}, status=400)

        ip_str = socket.gethostbyname(hostname)
        ip_obj = ipaddress.ip_address(ip_str)

        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_reserved:
            return JsonResponse({'error': 'Access to internal networks denied'}, status=403)
    except socket.gaierror:
        return JsonResponse({'error': 'DNS resolution failed'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'URL validation error: {str(e)}'}, status=400)
    # === КОНЕЦ ФИКСА ===

    try:
        response = requests.get(url, timeout=5)
        content = response.text

        # === СОХРАНЕНИЕ В ФАЙЛ ===
        # Создаём папку для скачанных документов
        docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'downloaded_docs')
        os.makedirs(docs_dir, exist_ok=True)

        # Генерируем имя файла из URL
        parsed = urlparse(url)
        filename = f"{parsed.hostname}_{parsed.path.replace('/', '_') or 'index'}.txt"
        filepath = os.path.join(docs_dir, filename)

        # Сохраняем текст
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        # === КОНЕЦ СОХРАНЕНИЯ ===

        return JsonResponse({
            'status': 'success',
            'preview': content[:300],
            'saved_to': filepath
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def download_file(request):
    file_path = request.GET.get('path', '')

    if not file_path:
        return JsonResponse({'error': 'File path not specified'}, status=400)

    # Защита от path traversal — файл должен быть внутри downloaded_docs
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'downloaded_docs')
    docs_dir = os.path.realpath(docs_dir)

    full_path = os.path.realpath(os.path.join(docs_dir, os.path.basename(file_path)))

    # Проверяем, что путь внутри разрешённой папки
    if not full_path.startswith(docs_dir):
        return JsonResponse({'error': 'Access denied'}, status=403)

    if not os.path.exists(full_path):
        return JsonResponse({'error': 'File not found'}, status=404)

    return FileResponse(
        open(full_path, 'rb'),
        as_attachment=True,
        filename=os.path.basename(full_path)
    )