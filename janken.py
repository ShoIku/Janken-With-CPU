import tkinter as tk
from PIL import Image, ImageTk
import cv2
import random

def get_hand_shape(cnt):
    if cnt is None or len(cnt) < 3:
        return "unknown"

    hull = cv2.convexHull(cnt, returnPoints=False) # 凸包
    if hull is None or len(hull) < 3:
        return "unknown"

    try:
        defects = cv2.convexityDefects(cnt, hull) # 凸性欠陥
    except cv2.error:
        return "unknown"

    if defects is None:
        return "gu"

    finger_count = 0
    for i in range(defects.shape[0]):
        s, e, f, d = defects[i, 0]
        if d > 10000:
            finger_count += 1

    if finger_count == 0:
        return "gu"
    elif finger_count == 1 or finger_count == 2:
        return "choki"
    elif finger_count >= 4:
        return "pa"
    else:
        return "gu"

def judge(player, cpu):
    if player == cpu:
        return "あいこ"
    if (player == "gu" and cpu == "choki") or \
       (player == "choki" and cpu == "pa") or \
       (player == "pa" and cpu == "gu"):
        return "あなたの勝ち！"
    else:
        return "あなたの負け..."

def show_frame():
    global last_hand_shape

    ret, frame = cap.read()
    if not ret:
        return

    frame = cv2.flip(frame, 1)
    roi = frame[100:300, 100:300]
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) # グレースケールに変換

    _, thresh = cv2.threshold(gray, 70, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU) # 二値化処理

    contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE) # 画像から輪郭リストを抽出

    if contours:
        cnt = max(contours, key=cv2.contourArea) # 最も大きい輪郭を選択
        if cv2.contourArea(cnt) > 2000: 
            last_hand_shape = get_hand_shape(cnt) # 手の形を認識

    cnt_shifted = cnt + [100, 100]  # ROI → 全体フレームへの座標変換
    cv2.drawContours(frame, [cnt_shifted], -1, (255, 0, 0), 2) # 輪郭を青く描画

    hull = cv2.convexHull(cnt, returnPoints=True) # 凸包を計算
    hull_shifted = hull + [100, 100]
    cv2.polylines(frame, [hull_shifted], isClosed=True, color=(0, 0, 255), thickness=2) # 凸包を赤く描画

    hand_label.config(text=f"認識中の手の形: {last_hand_shape}")

    cv2.rectangle(frame, (100, 100), (300, 300), (0, 255, 0), 2)

    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(img)
    imgtk = ImageTk.PhotoImage(image=img)
    camera_label.imgtk = imgtk
    camera_label.configure(image=imgtk)

    thresh_with_contours = cv2.cvtColor(thresh.copy(), cv2.COLOR_GRAY2BGR)
    if contours:
        cv2.drawContours(thresh_with_contours, contours, -1, (0, 0, 255), 2)

    camera_label.after(30, show_frame)

def start_janken():
    cpu_label.config(image="")
    cpu_label.image = None
    result_label.config(text="")
    messages = ["最初は", "グー", "じゃんけん", "ぽん！"]
    def countdown(i):
        if i < len(messages):
            status_label.config(text=messages[i])
            root.after(1000, countdown, i+1)
        else:
            do_janken()

    countdown(0)

def do_janken():
    player = last_hand_shape
    cpu = random.choice(["gu", "choki", "pa"])
    result = judge(player, cpu)

    img = Image.open(f"images/{cpu}.png")
    img = img.resize((200, 200))  
    cpu_image = ImageTk.PhotoImage(img)

    cpu_label.config(image=cpu_image)
    cpu_label.image = cpu_image

    result_label.config(text=f"あなた: {player} / CPU: {cpu}\n→ {result}")

last_hand_shape = "unknown"
cap = cv2.VideoCapture(0)

root = tk.Tk()
root.title("じゃんけんマシン")

left_frame = tk.Frame(root)
left_frame.pack(side="left")

hand_label = tk.Label(left_frame, font=("Helvetica", 18), width=20, height=2, anchor="w", justify="left")
hand_label.pack(pady=10)

tk.Button(left_frame, text="じゃんけん開始", font=("Helvetica", 14), command=start_janken).pack(pady=10)
cpu_label = tk.Label(left_frame)
cpu_label.pack(pady=10)
status_label = tk.Label(left_frame, font=("Helvetica", 18))
status_label.pack(pady=10)
result_label = tk.Label(left_frame, font=("Helvetica", 16))
result_label.pack(pady=10)

camera_label = tk.Label(root)
camera_label.pack(side="right")

show_frame()
root.mainloop()

cap.release()
cv2.destroyAllWindows()
