# KESBEES: Keystroke Based Essay Examination System

KESBEES is a web application for online essay exams. It predicts an essay score from how a student types and uses gaze tracking and face recognition to check that the same person is taking the exam.

I built it with Prathipati Jithendra as our B.Tech final project at Andhra University College of Engineering, under the guidance of Prof. V. Valli Kumari.

## How it works

Each student takes two tests in the same session.

1. **Mock test (3 minutes).** The student types a random sequence of characters. We use this to record their face and to train the gaze model on their own data.
2. **Real exam (30 minutes).** The student writes an essay on a random question. The system keeps recording and compares the student's face and gaze with the mock test.

At the end, the student sees a score and one of three results:

| Result | Meaning |
|---|---|
| Genuine | The keystroke and gaze scores both meet their limits |
| Suspicious | One of the two scores is below its limit |
| Impostor detected | Both scores are below their limits |

The limits are 0.40 for keystrokes and 0.65 for gaze. Both are set at the top of `application.py`.

## What we measure

**Typing.** The browser logs every key press with its timing and the text that changed. From this log we calculate features such as typing speed, pause length, deletions, insertions and bursts of writing. A voting regressor that combines eight models uses these features to predict an essay score. We trained it on the Kaggle dataset "Linking Writing Processes to Writing Quality", which has keystroke logs and essay scores from 2,471 writers.

**Gaze.** We divide the keyboard into left, center and right zones. On every fourth key press, the system takes a webcam frame and reads the eye positions, head position and facial expression values with MediaPipe. A voting classifier predicts which zone the student is looking at and we compare that with the zone of the key they typed.

**Face.** face-api.js compares the face in the real exam with the one from the mock test. A distance above 0.5 counts as a different person.

## Exam rules

The real exam gives one warning and ends on the second violation of the same type. These are the violations it checks for:

- Switching to another tab
- No face in front of the camera for 10 seconds
- A different person in front of the camera

It also shows an alert when it sees two faces. Copy and paste are blocked in the answer box.

## Results

We kept 20% of the Kaggle data for testing. These values are read from the charts in our project report, so they are approximate.

| Model | R² | RMSE |
|---|---|---|
| Random Forest | 0.68 | 0.50 |
| Gradient Boosting | 0.68 | 0.50 |
| Extra Trees | 0.68 | 0.50 |
| XGBoost | 0.68 | 0.50 |
| Voting Regressor (final) | 0.69 | 0.49 |

These numbers show how well the model predicts essay scores. They do not show how well the system identifies a person.

## Limitations

- The keystroke score comes from an essay scoring model. It is not compared with the student's own typing in the mock test, so a low score is weak evidence of impersonation.
- Poor lighting or a low quality webcam makes face and gaze detection less reliable.
- People type differently when they are nervous or tired or when they use a different keyboard, so a genuine student can be flagged.
- The limits are fixed for everyone. Limits set for each student would be fairer.
- The gaze check assumes that students look at the keyboard, so it does not suit people who touch type.
- The system records video, the screen and biometric data. Real use would need clear consent and secure storage.

A flag should lead to a review by a person. It should not be treated as proof of cheating.

## Built with

Python, Flask, scikit-learn, XGBoost, LightGBM, pandas, JavaScript, TensorFlow.js, MediaPipe and face-api.js.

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
- Compare each student's typing with their own mock test
- Add mouse movement as another signal

## Reference

K. S. Killourhy and R. A. Maxion, "Comparing Anomaly-Detection Algorithms for Keystroke Dynamics," IEEE/IFIP International Conference on Dependable Systems and Networks, 2009.
