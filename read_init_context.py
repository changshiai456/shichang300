import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

with open('床垫300款排名与SKU价格交互分析大屏.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = 1334578
print(text[max(0, idx-500):idx+500])
