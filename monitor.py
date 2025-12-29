import requests
import os

# 從環境變數讀取 Token
LINE_TOKEN = os.getenv("LINE_TOKEN")
LAST_DATE_FILE = "last_date.txt"

def send_line_notification(message):
    url = "https://notify-api.line.me/api/notify"
    headers = {"Authorization": f"Bearer {LINE_TOKEN}"}
    data = {"message": message}
    try:
        response = requests.post(url, headers=headers, data=data)
        print(f"Notification sent: {response.status_code}")
    except Exception as e:
        print(f"Error sending notification: {e}")

def check_twse():
    # 證交所 API
    url = "https://www.twse.com.tw/rwd/zh/fund/BFI82U?response=json"
    res = requests.get(url)
    data = res.json()
    
    if data.get("stat") == "OK":
        current_date = data["date"]
        
        # 讀取最後紀錄的日期
        last_date = ""
        if os.path.exists(LAST_DATE_FILE):
            with open(LAST_DATE_FILE, "r") as f:
                last_date = f.read().strip()

        # 如果日期更新了，就發送通知
        if current_date != last_date:
            total_diff = data["data"][-1][-1] # 取得合計買賣超金額
            
            msg = f"\n📢 證交所三大法人更新！\n日期：{current_date}\n今日合計買賣超：{total_diff} 元"
            print(msg)
            send_line_notification(msg)

            # 更新日期存檔
            with open(LAST_DATE_FILE, "w") as f:
                f.write(current_date)
            
            # 將變更存回 GitHub (讓下一次可以比對)
            os.system('git config --global user.name "github-actions[bot]"')
            os.system('git config --global user.email "github-actions[bot]@users.noreply.github.com"')
            os.system(f'git add {LAST_DATE_FILE}')
            os.system('git commit -m "Update last date [skip ci]"')
            os.system('git push')
        else:
            print(f"資料日期 {current_date} 尚未更新...")

if __name__ == "__main__":
    check_twse()
