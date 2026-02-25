"""
RPS Hand Robot with Camera Detection and Markov Prediction
Author: Arizal I. W.
Platform: Raspberry Pi
Description:
This system detects hand gestures using MediaPipe and predicts
the next move using a first-order Markov Chain.
"""

import cv2
import mediapipe as mp
import RPi.GPIO as GPIO
from RPLCD.i2c import CharLCD
from time import sleep
import random

# Initialize LCD
lcd = CharLCD(i2c_expander='PCF8574', address=0x27, port=1, cols=16, rows=2)

# Initialize Mediapipe Hands
mp_hands = mp.solutions.hands

# GPIO Pin Setup
BUTTON_PIN = 18
SERVO1_PIN = 23
SERVO2_PIN = 24
SERVO3_PIN = 25
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(SERVO1_PIN, GPIO.OUT)
GPIO.setup(SERVO2_PIN, GPIO.OUT)
GPIO.setup(SERVO3_PIN, GPIO.OUT)

# Initialize PWM for Servos
servo1 = GPIO.PWM(SERVO1_PIN, 50)  # 50Hz frequency
servo2 = GPIO.PWM(SERVO2_PIN, 50)
servo3 = GPIO.PWM(SERVO3_PIN, 50)

servo1.start(0)  # Neutral position
servo2.start(0)
servo3.start(0)

# Transition matrix for Markov Chain with small initial weights
# First-order Markov Chain transition matrix
# Each row represents previous player move
# Columns represent probability count for next move:
# [Rock, Paper, Scissors]
transition_matrix = {
    'Rock': [1, 1, 1],
    'Paper': [1, 1, 1],
    'Scissors': [1, 1, 1]
}

# Functions
def get_gesture(finger_count):
    gestures = {0: "Rock", 2: "Scissors", 4: "Paper"}
    return gestures.get(finger_count, "Unknown")

def determine_result(player, pi_move):
    if player == pi_move:
        return "Draw"
    win_conditions = {
        ("Rock", "Scissors"),
        ("Scissors", "Paper"),
        ("Paper", "Rock"),
    }
    return "Win" if (player, pi_move) in win_conditions else "Lose"

def wait_for_button_press():
    #lcd.clear()
    lcd.cursor_pos = (1, 0)
    lcd.write_string("Press to Play")
    while GPIO.input(BUTTON_PIN):
        sleep(0.1)

def predict_next_move(last_move):
    # Predict player's next move using transition probabilities
    # Then select counter move to maximize win probability
    moves = ['Rock', 'Paper', 'Scissors']
    next_move_probabilities = transition_matrix[last_move]
    total = sum(next_move_probabilities)
    probabilities = [count / total for count in next_move_probabilities]
    predicted_player_move = random.choices(moves, probabilities)[0]

    # Counter the predicted move
    counter_moves = {
        'Rock': 'Paper',      # Counter Rock with Paper
        'Paper': 'Scissors',  # Counter Paper with Scissors
        'Scissors': 'Rock'    # Counter Scissors with Rock
    }
    return counter_moves[predicted_player_move]

def update_transition_matrix(previous_move, player_move):
    # Update transition frequency based on observed player move
    # This allows adaptive learning during gameplay
    if previous_move == "Rock":
        if player_move == "Rock":
            transition_matrix['Rock'][0] += 1
        elif player_move == "Paper":
            transition_matrix['Rock'][1] += 1
        elif player_move == "Scissors":
            transition_matrix['Rock'][2] += 1
    elif previous_move == "Paper":
        if player_move == "Rock":
            transition_matrix['Paper'][0] += 1
        elif player_move == "Paper":
            transition_matrix['Paper'][1] += 1
        elif player_move == "Scissors":
            transition_matrix['Paper'][2] += 1
    elif previous_move == "Scissors":
        if player_move == "Rock":
            transition_matrix['Scissors'][0] += 1
        elif player_move == "Paper":
            transition_matrix['Scissors'][1] += 1
        elif player_move == "Scissors":
            transition_matrix['Scissors'][2] += 1

    print(f"Updated Transition Matrix: {transition_matrix}")

def move_servo_for_gesture(gesture):
    servo1.ChangeDutyCycle(0)
    servo2.ChangeDutyCycle(0)
    servo3.ChangeDutyCycle(0)

    if gesture == "Rock":
        print("moving servo1 for rock")
        servo1.ChangeDutyCycle(7.5)  # Adjust for Rock
    elif gesture == "Paper":
        print("moving servo2 for paper")
        servo2.ChangeDutyCycle(7.5)  # Adjust for Paper
    elif gesture == "Scissors":
        print("moving servo3 for scissors")
        servo3.ChangeDutyCycle(7.5)  # Adjust for Scissors

    sleep(1)  # Allow time for movement

    # Stop PWM to prevent twitching
    servo1.ChangeDutyCycle(0)
    servo2.ChangeDutyCycle(0)
    servo3.ChangeDutyCycle(0)

def reset_servos():
    servo1.ChangeDutyCycle(2.5)  # Neutral position
    servo2.ChangeDutyCycle(2.5)
    servo3.ChangeDutyCycle(2.5)
    sleep(1)
    servo1.ChangeDutyCycle(0)
    servo2.ChangeDutyCycle(0)
    servo3.ChangeDutyCycle(0)

# Video Capture
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
#cap.set(cv2.CAP_PROP_FPS, 10)

previous_player_move = "Rock"

with mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.3) as hands:
    while True:
        wait_for_button_press()
        reset_servos()
        
        lcd.clear()
        lcd.write_string("Detecting...")
        player_gesture = "Unknown"

        while True:
            for _ in range(3):
                cap.grab()
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to capture frame.")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)

            if not results.multi_hand_landmarks:
                #lcd.clear()
                lcd.cursor_pos = (1, 0)
                lcd.write_string("Ready")
                sleep(1)
                break

        detection_attempts = 0
        while player_gesture == "Unknown":
            for _ in range(3):
                cap.grab()
            ret,frame = cap.read()
            if not ret:
                print("Error: Failed to capture frame.")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)

            if not results.multi_hand_landmarks:
                detection_attempts += 1
                if detection_attempts > 10:
                    player_gesture = "No Hand"
                continue

            for hand_landmarks in results.multi_hand_landmarks:
                landmarks = hand_landmarks.landmark
                extended_fingers = 0
                for i in [8, 12, 16, 20]:
                    if landmarks[i].y < landmarks[i - 2].y:
                        extended_fingers += 1

                player_gesture = get_gesture(extended_fingers)
                break

            lcd.clear()
            if player_gesture not in ["Rock", "Paper", "Scissors"]:
                #lcd.write_string("No hand detected")
                #sleep(2)
                continue

            lcd.write_string(f"You: {player_gesture}")

            update_transition_matrix(previous_player_move, player_gesture)
            pi_gesture = predict_next_move(previous_player_move)
            lcd.cursor_pos = (1, 0)
            lcd.write_string(f"Pi: {pi_gesture}")
            sleep(2)

            result = determine_result(player_gesture, pi_gesture)
            move_servo_for_gesture(pi_gesture)
            lcd.clear()
            lcd.write_string(f"Result: {result}")
            previous_player_move = player_gesture
            #lcd.cursor_pos = (1, 0)
            #lcd.write_string("Press to Replay")

            #reset_servos()
        
# Clean up
cap.release()
servo1.stop()
servo2.stop()
servo3.stop()
GPIO.cleanup()
