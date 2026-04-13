import cv2
import mediapipe as mp
import numpy as np

class HandTracker:
    def __init__(self):
        # Initialize MediaPipe Hands
        try:
            self.mp_hands = mp.solutions.hands
        except AttributeError:
            # Fallback for unusual installations
            from mediapipe.python.solutions import hands as mp_hands
            self.mp_hands = mp_hands

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils

        # Initialize webcam
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        self.landmarks = None
        self.frame = None

    def get_frame_and_landmarks(self):
        """Capture a frame from webcam and process hand landmarks."""
        ret, frame = self.cap.read()
        if not ret:
            return None, None

        # Flip horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        self.frame = frame
        if results.multi_hand_landmarks:
            self.landmarks = results.multi_hand_landmarks[0]
        else:
            self.landmarks = None

        return frame, self.landmarks

    def get_index_tip_normalized(self, screen_width, screen_height):
        """
        Returns normalized (0-1) coordinates of the index finger tip.
        The frame is already mirrored, so we use raw x (no extra inversion).
        """
        if self.landmarks:
            tip = self.landmarks.landmark[8]   # Index finger tip
            x = tip.x
            y = tip.y
            return x, y
        return None, None

    def release(self):
        """Release the webcam and close windows."""
        self.cap.release()
        cv2.destroyAllWindows()