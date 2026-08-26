from flask import Flask, request
import requests, hmac, hashlib, time

app = Flask(__name__)

FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/71762187-75e4-41d2-92f0-3ea034358342"
FEISHU_SECRET = "afd8ebad7f034edb83f1a2988da30318"

def gen_sign(secret):
    timestamp = str(int(time.time()))
    string = f"{timestamp}\n{secret}"
    sign = hmac.new(secret.encode('utf-8'), string.encode('utf-8'), hashlib.sha256).hexdigest()
    return timestamp, sign

@app.route('/webhook', methods=['POST'])
def handle_order():
    data = request.json or {}
    print("收到数据:", data)

    order_id = data.get('order_id') or data.get('id') or '未知'
    amount = data.get('amount') or data.get('total') or 0
    customer = data.get('customer') or data.get('buyer') or '未知'

    timestamp, sign = gen_sign(FEISHU_SECRET)
    card = {
        "msg_type": "interactive",
        "timestamp": timestamp,
        "sign": sign,
        "card": {
            "schema": "2.0",
            "config": {"summary": {"content": f"新订单：{order_id}"}},
            "body": {
                "elements": [
                    {"tag": "markdown", "content": "**新订单通知** <text_tag color='orange'>待处理</text_tag>"},
                    {"tag": "markdown", "content": f"订单号：**{order_id}**\n金额：**¥{amount}**\n客户：**{customer}**"}
                ]
            }
        }
    }

    resp = requests.post(FEISHU_WEBHOOK, json=card)
    print("飞书响应:", resp.status_code, resp.text)
    return {"status": "ok"}

@app.route('/')
def health():
    return "服务运行中"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
