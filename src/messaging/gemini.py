import urllib.request
import json
import os

def ask_gemini(context, question):
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return '[AI] Gemini desactive - pas de cle API'
    url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=' + api_key
    payload = json.dumps({
        'contents': [{'role': 'user', 'parts': [{'text': 'Contexte: ' + context + '\nQuestion: ' + question}]}]
    }).encode()
    try:
        req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=5) as r:
            result = json.loads(r.read())
            return result['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        return '[AI] Gemini inaccessible : ' + str(e)