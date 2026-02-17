import mediapipe as mp
import cv2
import time
import pyautogui
import math
import subprocess
import os
import pyttsx3
import webbrowser
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL

# Voice Engine
engine = pyttsx3.init()
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Audio setup
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))

# Webcam setup
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# Mediapipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Timing
strt_time = 0
end_time = 0
last_gesture_time = 0
gesture_delay = 2

def fingers_up(hand_landmarks):
    fingers = []
    tip_ids = [4, 8, 12, 16, 20]
    # Thumb
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 1].x:
        fingers.append(1)
    else:
        fingers.append(0)
    # Other fingers
    for id in range(1, 5):
        if hand_landmarks.landmark[tip_ids[id]].y < hand_landmarks.landmark[tip_ids[id] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

while True:
    success, frame = cap.read()
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for hand_lms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_lms, mp_hands.HAND_CONNECTIONS)
            lm_list = [(int(lm.x * frame.shape[1]), int(lm.y * frame.shape[0])) for lm in hand_lms.landmark]
            fingers = fingers_up(hand_lms)

            def dist(a, b): return math.hypot(lm_list[a][0] - lm_list[b][0], lm_list[a][1] - lm_list[b][1])
            thumb_index = dist(4, 8)
            thumb_middle = dist(4, 12)
            thumb_ring = dist(4, 16)

            current_time = time.time()

            # ✅ Volume Control (only thumb and index up)
            if fingers == [1, 1, 0, 0, 0]:
                try:
                    volume_level = min(thumb_index / 250, 1.0)
                    volume.SetMasterVolumeLevelScalar(volume_level, None)
                    cv2.putText(frame, f"Volume: {int(volume_level*100)}%", (10, 130), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
                except:
                    pass

            # Open JARVIS page (HTML)
            if fingers == [1, 0, 0, 0, 1] and (current_time - last_gesture_time > gesture_delay):
               webbrowser.open("file:///C:/Users/shaik/OneDrive/Desktop/Jarvis-AI-main/AI.html")
               cv2.putText(frame, "Opening JARVIS UI", (900, 500), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
               last_gesture_time = current_time


            # Screenshot
            if thumb_index > 180 and fingers[4] == 1 and (current_time - last_gesture_time > gesture_delay):
                pyautogui.screenshot().save("screenshot.png")
                cv2.putText(frame, "Screenshot Taken", (900, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
                last_gesture_time = current_time

            # Notepad
            if all(fingers) and (current_time - last_gesture_time > gesture_delay):
                subprocess.Popen(["notepad.exe"])
                cv2.putText(frame, "Notepad Opened", (900, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 3)
                last_gesture_time = current_time

            # Play/Pause
            if fingers == [0, 1, 0, 0, 0] and (current_time - last_gesture_time > gesture_delay):
                pyautogui.press("playpause")
                cv2.putText(frame, "Play/Pause", (900, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
                last_gesture_time = current_time

            # Zoom In
            if thumb_middle < 50 and (current_time - last_gesture_time > gesture_delay):
                pyautogui.hotkey('ctrl', '+')
                cv2.putText(frame, "Zoom In", (900, 220), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
                last_gesture_time = current_time

            # Zoom Out
            if thumb_ring < 50 and (current_time - last_gesture_time > gesture_delay):
                pyautogui.hotkey('ctrl', '-')
                cv2.putText(frame, "Zoom Out", (900, 260), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 3)
                last_gesture_time = current_time

            # Open Chrome
            if fingers == [0, 1, 1, 0, 0] and (current_time - last_gesture_time > gesture_delay):
                subprocess.Popen(["C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "https://www.google.com"])
                cv2.putText(frame, "Opening Browser", (900, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 128, 255), 3)
                last_gesture_time = current_time

            # Close Chrome
            if fingers[:3] == [1, 1, 1] and fingers[3:] == [0, 0] and (current_time - last_gesture_time > gesture_delay):
                os.system("taskkill /im chrome.exe /f")
                cv2.putText(frame, "Closing Chrome", (900, 340), cv2.FONT_HERSHEY_SIMPLEX, 1, (128, 0, 255), 3)
                last_gesture_time = current_time

            # Voice Feedback: Fist
            if fingers == [0, 0, 0, 0, 0] and (current_time - last_gesture_time > gesture_delay):
                speak("How can I help you?")
                cv2.putText(frame, "Voice Assistant Activated", (900, 380), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 128), 3)
                last_gesture_time = current_time

            # Next Slide (Index + Ring)
            if fingers == [0, 1, 0, 1, 0] and (current_time - last_gesture_time > gesture_delay):
                pyautogui.press("right")
                cv2.putText(frame, "Next Slide", (900, 420), cv2.FONT_HERSHEY_SIMPLEX, 1, (50, 200, 255), 3)
                last_gesture_time = current_time

            # Previous Slide (Index + Middle)
            if fingers == [0, 1, 1, 0, 0] and (current_time - last_gesture_time > gesture_delay):
                pyautogui.press("left")
                cv2.putText(frame, "Previous Slide", (900, 460), cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 200, 0), 3)
                last_gesture_time = current_time

    # FPS Display
    strt_time = time.time()
    frame_rate = 1 / (strt_time - end_time) if (strt_time - end_time) != 0 else 0
    end_time = strt_time
    cv2.putText(frame, f'FPS: {int(frame_rate)}', (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)

    # Show camera feed
    cv2.imshow('Gesture Control Pro+', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
