from flask import Flask, request
import datetime

app = Flask(__name__)

@app.route('/webhook', methods=['POST', 'GET'])
def webhook():
    if request.method == 'GET':
        return "Antenne ist aktiv. Stufe 100 bereit.", 200
    
    data = request.get_data(as_text=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("webhook_log.txt", "a") as f:
        f.write(f"--- Impuls erhalten: {timestamp} ---\n{data}\n\n")
    print(f"[*] Signal empfangen um {timestamp}!")
    return "Stufe 100: Empfangen", 200

if __name__ == '__main__':
    app.run(port=5000)
