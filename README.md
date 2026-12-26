# KESBEES: Keystroke Based Essay Examination System

KESBEES is a web application for online essay exams. It checks that the person writing the exam is the same person who registered, using three signals: how they type, where they look at the keyboard and their face.

I built it with Prathipati Jithendra as our B.Tech final project at Andhra University College of Engineering, under the guidance of Prof. V. Valli Kumari.

## How it works

Each student takes two tests in the same session.

1. **Mock test (3 minutes).** The student types a random sequence of characters. We use this to record their face and to train the gaze model on their own data.
2. **Real exam (30 minutes).** The student writes an essay on a random question. The system keeps recording and compares the session with what it learned earlier.

At the end, the student sees a score and one of three results:

| Result | Meaning |
|---|---|
| Genuine | Both the keystroke and gaze scores are above their limits |
| Suspicious | One of the two scores is below its limit |
| Impostor detected | Both scores are below their limits |

The limits are 0.40 for keystrokes and 0.65 for gaze. Both are set at the top of `application.py`.

## What we measure

**Typing.** The browser logs every key press with its timing and the text that changed. From this log we calculate features such as typing speed, pause length, deletions, insertions and bursts of writing. A voting regressor made of Random Forest, Gradient Boosting, Extra Trees and XGBoost turns these into a score, which is then adjusted by a distance measure.

**Gaze.** We divide the keyboard into left, center and right zones. On every fourth key press, the system takes a webcam frame and reads the eye positions, head position and facial expression values with MediaPipe. A voting classifier predicts which zone the student is looking at and we compare that with the zone of the key they typed.

**Face.** face-api.js compares the face in the real exam with the one from the mock test. A distance above 0.5 counts as a different person.

## Exam rules

The real exam gives one warning and ends on the second violation of the same type. These are the violations it checks for:

- Switching to another tab
- No face in front of the camera for 10 seconds
- A different person in front of the camera

It also shows an alert when it sees two faces. Copy and paste are blocked in the answer box.

## Results

| Model | R² | RMSE |
|---|---|---|
| Random Forest | 0.94 | 0.08 |
| Gradient Boosting | 0.93 | 0.09 |
| Extra Trees | 0.92 | 0.10 |
| Voting Regressor (final) | 0.95 | 0.07 |

The keystroke model is a regression model, so these numbers show how well it predicts the score. They do not show how often it identifies a person correctly.

The gaze classifier reached 89% accuracy on the training data and 87% on the test data.

## Limitations

- Poor lighting or a low quality webcam makes face and gaze detection less reliable.
- People type differently when they are nervous or tired or when they use a different keyboard, so a genuine student can be flagged.
- The limits are fixed for everyone. Limits set for each student would be fairer.
- The gaze check assumes that students look at the keyboard, so it does not suit people who touch type.
- The system records video, the screen and biometric data. Real use would need clear consent and secure storage.

A flag should lead to a review by a person. It should not be treated as proof of cheating.

## Built with

Python, Flask, scikit-learn, XGBoost, pandas, JavaScript, TensorFlow.js, MediaPipe and face-api.js.

## Files

| File | Purpose |
|---|---|
| `application.py` | Flask app, routes and final decision |
| `predict_pipeline.py` | Saves session data and runs the models |
| `index.html` | Registration page |
| `mock.html` | Exam page, logging and monitoring |
| `questions.json` | Essay questions |
| `preprocessor.pkl` | Preprocessing for the keystroke features |
| `direction.pkl` | Trained gaze classifier |

This repository holds the main parts of the project. The trained keystroke model, the training scripts and the browser model files are not included, so the app will not run directly from a clone.

## What I would improve

- Test the system on more people and measure how often it wrongly flags genuine students
- Set the limits for each student using their own mock test
- Add mouse movement as another signal

## Reference

K. S. Killourhy and R. A. Maxion, "Comparing Anomaly-Detection Algorithms for Keystroke Dynamics," IEEE/IFIP International Conference on Dependable Systems and Networks, 2009.
