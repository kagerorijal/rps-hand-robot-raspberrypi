# RPS Hand Robot with Camera Detection and Markov Prediction

An interactive Rock–Paper–Scissors robot built on Raspberry Pi that combines 
computer vision, probabilistic prediction, and mechanical actuation.

This system detects player hand gestures using MediaPipe, predicts the next move 
using a first-order Markov Chain, and physically displays the system’s choice 
using servo motors. The entire system runs in headless mode without monitor 
or keyboard.

---

## 📌 Overview

This project integrates:

- Computer Vision (MediaPipe Hand Tracking)
- Probabilistic Modeling (Markov Chain)
- Embedded System Control (Raspberry Pi GPIO)
- Mechanical Actuation (Servo Motors)
- I2C Communication (16x2 LCD Display)

The robot is designed as an educational tool to demonstrate:
- Pattern recognition
- Probabilistic decision making
- Human-machine interaction
- Embedded system integration

---

## 🧠 System Architecture

### Input
- USB Webcam
- Push Button (Game Trigger)

### Processing
- MediaPipe for real-time hand landmark detection
- Finger counting logic (0 = Rock, 2 = Scissors, 4 = Paper)
- First-order Markov Chain for adaptive prediction

### Output
- 3x Servo motors (Rock / Paper / Scissors representation)
- I2C 16x2 LCD for game status
- Console debug output

---

## 🔄 Algorithm

### 1️⃣ Gesture Detection

MediaPipe detects 21 hand landmarks.
Extended fingers are determined by comparing fingertip position 
with lower joint coordinates.

Mapping:
- 0 fingers → Rock
- 2 fingers → Scissors
- 4 fingers → Paper

---

### 2️⃣ Markov Chain Prediction

A first-order transition matrix tracks player move transitions:

Each state stores frequency counts of:
[Rock, Paper, Scissors]

The system:
1. Predicts the player’s next move using transition probabilities
2. Selects the counter move to maximize win probability
3. Updates transition matrix after each round (adaptive learning)

---

## ⚙️ Hardware Used

- Raspberry Pi (Headless operation)
- USB Webcam
- 3x Servo Motors
- I2C LCD 16x2 (PCF8574)
- Push Button
- External Power Supply

GPIO Configuration:
- Button → GPIO 18
- Servo 1 → GPIO 23
- Servo 2 → GPIO 24
- Servo 3 → GPIO 25
- LCD → I2C (SDA/SCL)

---

## 📊 Experimental Results

### MediaPipe Detection Accuracy
Average accuracy: **88%**

Detection accuracy decreases as camera distance increases.

---

### Markov Chain Performance (30 rounds)

- Win  : 43%
- Lose : 33%
- Draw : 23%

The adaptive prediction improves win probability compared to pure random play.

---

### Average System Response Time

Mean response time per round: **7.12 seconds**

---

## 🗂 Project Structure
