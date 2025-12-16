import cv2
import mediapipe as mp
import pyautogui
import time

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# Camera
cap = cv2.VideoCapture(0)

# Scroll settings
SCROLL_AMOUNT = 300
SCROLL_DELAY = 1
last_scroll_time = 0

def count_fingers(hand_landmarks):
    fingers = 0
    
    # Tip landmarks
    tips = [8, 12, 16, 20]
    
    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers += 1

    # Other fingers
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers += 1
            
    return fingers

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                img, hand_landmarks, mp_hands.HAND_CONNECTIONS
            )

            finger_count = count_fingers(hand_landmarks)
            current_time = time.time()

            # Open palm (5 fingers) → Scroll Up
            if finger_count == 5 and current_time - last_scroll_time > SCROLL_DELAY:
                pyautogui.scroll(SCROLL_AMOUNT)
                last_scroll_time = current_time
                cv2.putText(img, "Scrolling UP", (10, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # Fist (0 fingers) → Scroll Down
            elif finger_count == 0 and current_time - last_scroll_time > SCROLL_DELAY:
                pyautogui.scroll(-SCROLL_AMOUNT)
                last_scroll_time = current_time
                cv2.putText(img, "Scrolling DOWN", (10, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Gesture Controlled Scrolling", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
