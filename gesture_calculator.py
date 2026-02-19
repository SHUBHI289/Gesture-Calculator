import cv2
import numpy as np
import mediapipe as mp

# Hand detection setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

# Calculator buttons
buttons = ["7", "8", "9", "+",
           "4", "5", "6", "-",
           "1", "2", "3", "*",
           "C", "0", "=", "/"]

# Create window for buttons
def draw_buttons(img):
    x, y, w, h = 20, 100, 60, 60
    for i, btn in enumerate(buttons):
        row = i // 4
        col = i % 4
        cx = x + col * w
        cy = y + row * h
        cv2.rectangle(img, (cx, cy), (cx + w, cy + h), (0, 255, 255), -1)
        cv2.putText(img, btn, (cx + 20, cy + 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    return img

# Math logic
expression = ""
import time
last_click_time = 0
click_delay = 1  # seconds


# Open webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)  # Mirror view
    h, w, c = frame.shape

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    frame = draw_buttons(frame)

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        


        # Get coordinates of index and thumb fingertips
        index = hand_landmarks.landmark[8]
        thumb = hand_landmarks.landmark[4]

        ix, iy = int(index.x * w), int(index.y * h)
        tx, ty = int(thumb.x * w), int(thumb.y * h)

        # Pinch detection
        distance = np.hypot(ix - tx, iy - ty)
        current_time = time.time()

        if distance < 40 and (current_time - last_click_time) > click_delay:
            col = (ix - 20) // 60
            row = (iy - 100) // 60
            idx = row * 4 + col
            if 0 <= idx < len(buttons):
                btn_val = buttons[idx]
                last_click_time = current_time  # update click time

                cv2.putText(frame, f"Pressed: {btn_val}", (20, 80),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

                if btn_val == "C":
                    expression = ""
                elif btn_val == "=":
                    try:
                        expression = str(eval(expression))
                    except:
                        expression = "Error"
                else:
                    expression += btn_val


    # Show expression
    cv2.rectangle(frame, (20, 20), (400, 70), (255, 255, 255), -1)
    cv2.putText(frame, expression, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 3)

    cv2.imshow("Gesture Calculator", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
