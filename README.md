# Educational_Games_Collection
A collection of seven educational mini-games built with Pygame, including a hand-tracking Fruit Ninja clone, word spelling snake, math baseball, memory matching, quiz, rhythm game, and solar system puzzle. Perfect for learning Python game development or for classroom use.

## Games Included

| Game | Description | Learning Focus |
|------|-------------|----------------|
| **Hand Fruit Ninja** | Slice fruits using your hand via webcam (or simulate with mouse). Avoid bombs! | Hand-eye coordination, reaction time |
| **Hungry Word Worm** | Snake-style game where you eat letters in the correct order to spell words. | Spelling, vocabulary |
| **Math Baseball Pitcher** | Aim with arrow keys and throw baseballs at targets showing the correct answer to math problems. | Addition, subtraction, multiplication |
| **Memory Matrix** | Classic card matching game with sparkle effects. | Memory, concentration |
| **Quiz** | Multiple-choice quiz with customizable questions. | General knowledge, any subject |
| **Rhythm Frog** | Hit notes in time with the music by moving between lanes. | Rhythm, timing |
| **Solar Snap** | Place planets at their correct orbital distances around the Sun. | Astronomy, solar system |

## Requirements

- Python 3.7 or higher
- Pygame
- OpenCV (for Hand Fruit Ninja)
- MediaPipe (for Hand Fruit Ninja)

Install the required packages:

```bash
pip install pygame opencv-python mediapipe
```

> **Note:** Hand Fruit Ninja requires a webcam. The other games run without additional hardware.

## How to Run

Each game is contained in its own folder. Navigate to the folder and run the main Python file.

### Hand Fruit Ninja
```bash
cd hand_fruit_ninja_py
python main.py
```

### Hungry Word Worm
```bash
cd "Hungry Word Worm"
python "Hungry Word Worm.py"
```

### Math Baseball Pitcher
```bash
cd "Math Baseball Pitcher"
python math_baseball.py
```

### Memory Matrix
```bash
cd "Memory Matrix"
python Memory_Matrix.py
```

### Quiz
```bash
cd quiz
python main.py
```

### Rhythm Frog
```bash
cd "Rhythm Frog"
python Rhythm_Frog.py
```

### Solar Snap
```bash
cd "Solar Snap"
python Solar_Snap.py
```

## Controls & Gameplay

### Hand Fruit Ninja
- **Hand tracking**: Move your index finger to control the cursor. Slice fruits by moving through them.
- **P** – Pause
- **R** – Restart
- **S** – Simulate hand (mouse fallback)
- **+ / -** – Adjust fruit speed
- **↑ / ↓** – Adjust spawn interval
- **[ / ]** – Adjust hand sensitivity
- **ESC** – Quit

### Hungry Word Worm
- **Arrow keys** – Move the snake
- Eat letters in the correct order to spell the displayed word. Wrong letters end the game.

### Math Baseball Pitcher
- **Arrow keys** – Move aiming cursor
- **Space** – Throw the ball
- Hit the target with the correct answer to score. Wrong answers lose a life.

### Memory Matrix
- **Mouse click** – Flip cards
- Find matching pairs. All matches win the game.

### Quiz
- **Mouse click** – Select answer
- Answer questions from a JSON file. Score displayed at the end.

### Rhythm Frog
- **↑ / ↓** – Move between lanes
- **Space** – Hit note when it aligns with the target line
- Timing affects score (Perfect, Good, OK).

### Solar Snap
- **Tab** – Cycle through planets in inventory
- **Arrow keys** – Move selected planet
- **Space** – Snap planet into orbit when close to correct distance
- Place all 8 planets at their proper orbital radii.

## Project Structure

```
educational-games/
├── hand_fruit_ninja_py/
│   ├── main.py
│   ├── game_manager.py
│   ├── hand_tracker.py
│   ├── fruit.py
│   ├── bomb.py
│   ├── config.py
│   ├── utils.py
│   └── assets/           # Images (not included – add your own)
├── Hungry Word Worm/
│   └── Hungry Word Worm.py
├── Math Baseball Pitcher/
│   └── math_baseball.py
├── Memory Matrix/
│   └── Memory_Matrix.py
├── quiz/
│   ├── main.py
│   └── questions.json
├── Rhythm Frog/
│   └── Rhythm_Frog.py
└── Solar Snap/
    └── Solar_Snap.py
```

## Assets

Some games require image assets. Placeholder images are generated if assets are missing, but you can enhance the experience by adding your own images to the appropriate `assets/` folders:

- **Hand Fruit Ninja**: `background.jpg`, fruit PNGs (`melon.png`, `orange.png`, etc.), `bomb.png`, `explosion.png`, life icons.

The other games use programmatic drawing and require no external assets.

## Customization

### Quiz Questions
Edit `quiz/questions.json` to add your own questions. Format:
```json
{
    "1": {
        "question": "What is the capital of France?",
        "correct": "Paris",
        "incorrect": ["London", "Berlin", "Madrid"]
    }
}
```

### Game Difficulty
- **Math Baseball**: Adjust `MIN_NUMBER`, `MAX_NUMBER_ADD`, etc. in the code.
- **Hand Fruit Ninja**: Modify `config.py` for physics, spawn rates, and sensitivity.

## Troubleshooting

- **Webcam not working (Hand Fruit Ninja)**: Ensure no other application is using the camera. Try changing camera index in `hand_tracker.py` (`cv2.VideoCapture(0)` to `1`).
- **Missing modules**: Run `pip install -r requirements.txt` (create one with the packages listed above).
- **Performance issues**: Reduce `FPS` in config or lower screen resolution.

## Contributing

Feel free to fork this repository, submit issues, or create pull requests. Suggestions for new educational games are welcome.

## License

This project is open-source and available under the MIT License. Educational use is encouraged.

---

**Enjoy learning while playing!**

---


