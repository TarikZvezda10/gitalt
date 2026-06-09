import os
import traceback
from urllib.parse import urljoin, urlparse
from flask import Flask, request, render_template_string, redirect, url_for
import requests
from bs4 import BeautifulSoup
import urllib3

# SSL警告（自己署名証明書による警告）を非表示にする
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

# Torプロキシ設定 (DNS解決もTor側で行うsocks5hプロトコル)
TOR_PROXY = {
    'http': 'socks5h://127.0.0.1:9050',
    'https': 'socks5h://127.0.0.1:9050'
}

# グローバル変数：相対パスを解決するためのベースURL保持用
CURRENT_ONION_BASE = ""

# 共通UIテンプレート（上部にURL入力バー、下部にコンテンツ表示エリア）
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Ethical Hacking Onion Gateway</title>
    <meta charset="utf-8">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 0; background: #f8f9fa; }
        .gateway-header { background: #1a1a1a; color: white; padding: 15px; position: sticky; top: 0; z-index: 9999; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .gateway-header form { display: flex; align-items: center; max-width: 1000px; margin: 0 auto; gap: 10px; }
        .gateway-header input { flex: 1; padding: 10px; border: 1px solid #444; border-radius: 4px; background: #2b2b2b; color: #fff; font-size: 14px; }
        .gateway-header button { padding: 10px 20px; background: #28a745; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; font-size: 14px; }
        .gateway-header button:hover { background: #218838; }
        .content-frame { max-width: 1200px; margin: 20px auto; padding: 20px; background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); min-height: 500px; }
        .error-box { background: #f8d7da; color: #721c24; padding: 15px; border-radius: 4px; border: 1px solid #f5c6cb; font-family: monospace; overflow-x: auto; }
    </style>
</head>
<body>
    <div class="gateway-header">
        <form method="POST" action="/go">
            <strong style="color: #007bff;">[Tor Proxy]</strong>
            <input type="text" name="url" placeholder="http://xxxx.onion" value="{{ current_url }}" required>
            <button type="submit">Access Site</button>
        </form>
    </div>
    <div class="content-frame">
        {{ content|safe }}
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    initial_msg = """
    <h3>Welcome to Onion Gateway Router</h3>
    <p>上部の入力バーに有効な <strong>.onion</strong> アドレスを入力し、[Access Site] を押してください。</p>
    <p style="color: #6c757d; font-size: 13px;">※注意: ダークウェブのサイトは応答が非常に遅いか、頻繁に閉鎖されているため、接続に時間がかかる場合があります。</p>
    """
    return render_template_string(HTML_TEMPLATE, content=initial_msg, current_url="")

@app.route('/go', methods=['POST'])
def proxy_post():
    target_url = request.form.get('url', '').strip()
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'http://' + target_url
    return redirect(url_for('proxy_get', url=target_url))

@app.route('/proxy', methods=['GET'])
def proxy_get():
    global CURRENT_ONION_BASE
    target_url = request.args.get('url', '').strip()
    
    if not target_url:
        return redirect(url_for('index'))
        
    parsed_url = urlparse(target_url)
    if '.onion' in parsed_url.netloc:
        CURRENT_ONION_BASE = f"{parsed_url.scheme}://{parsed_url.netloc}"

    try:
        # 一般的なブラウザ（Firefox/TorBrowser等）に見せかけるためのヘッダー
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; rv:102.0) Gecko/20100101 Firefox/102.0',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5'
        }
        
        print(f"[LOG] Fetching URL: {target_url}")
        
        # Torプロキシ経由でリクエストを送信 (タイムアウトを35秒に延長、SSL検証を無効化)
        response = requests.get(target_url, proxies=TOR_PROXY, headers=headers, timeout=35, verify=False)
        
        print(f"[LOG] Response Status Code: {response.status_code}")

        # 取得データがHTML以外（画像やバイナリなど）の場合のハンドリング
        content_type = response.headers.get('Content-Type', '')
        if 'text/html' not in content_type:
            return render_template_string(
                HTML_TEMPLATE, 
                content=f"<h3>Non-HTML Content Loaded</h3><p>Status: {response.status_code}</p><p>Type: {content_type}</p>", 
                current_url=target_url
            )

        # BeautifulSoupでHTML内のすべての相対パスをプロキシ経由の絶対パスに書き換える
        soup = BeautifulSoup(response.text, 'html.parser')
        for tag, attr in [('a', 'href'), ('img', 'src'), ('link', 'href'), ('script', 'src')]:
            for element in soup.find_all(tag):
                val = element.get(attr)
                if val and not val.startswith(('data:', 'javascript:')):
                    abs_url = urljoin(target_url, val)
                    element[attr] = f"/proxy?url={abs_url}"
                    
        return render_template_string(HTML_TEMPLATE, content=str(soup), current_url=target_url)
        
    except Exception as e:
        # エラーが発生した場合、最初のページに戻さず詳細を画面に強制描画する
        err_trace = traceback.format_exc()
        print(f"[ERROR]\n{err_trace}")
        
        error_html = f"""
        <h3>❌ Proxy Execution Failed</h3>
        <p><strong>Error Message:</strong> {str(e)}</p>
        <p>原因として、相手サイトがオフラインであるか、Tor回路の切断、またはタイムアウトが考えられます。</p>
        <div class="error-box">
            <pre>{err_trace}</pre>
        </div>
        """
        return render_template_string(HTML_TEMPLATE, content=error_html, current_url=target_url)

# 万が一書き漏れた相対パスやアセットがルート直下にアクセスしてきた場合の救済ルート
@app.route('/<path:path>', methods=['GET'])
def catch_all(path):
    global CURRENT_ONION_BASE
    if CURRENT_ONION_BASE:
        fixed_url = f"{CURRENT_ONION_BASE}/{path}"
        if request.query_string:
            fixed_url += f"?{request.query_string.decode('utf-8')}"
        return redirect(f"/proxy?url={fixed_url}")
    return "Link Resolution Error: Base URL lost.", 404

if __name__ == '__main__':
    # 開発環境用のデバッグモードをONにして起動
    app.run(host='0.0.0.0', port=8080, debug=True)

