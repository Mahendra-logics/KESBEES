import pickle
from flask import Flask,request,render_template,jsonify,redirect, url_for
import numpy as np
import pandas as pd
import base64
import os
import sys
from src.exception import CustomException
from src.logger import logging
import json
import random
from datetime import datetime

from src.pipeline.predict_pipeline import CustomData,PredictPipeline

application = Flask(__name__)
app=application
current_datetime = datetime.now().strftime('%Y%m%d_%H%M%S')

# Impersonation detection thresholds
KEYSTROKE_THRESHOLD = 0.40
DIRECTION_THRESHOLD = 0.65

# Load questions from JSON file
def load_questions():
    try:
        with open('questions.json', 'r') as f:
            data = json.load(f)
            return data['questions']
    except Exception as e:
        logging.error(f"Error loading questions: {e}")
        return ["Write an essay on Machine Learning and its applications."]

questions_bank = load_questions()

def get_random_question(reg_id):
    question = random.choice(questions_bank)
    return question

def detect_impersonation(keystroke_score, direction_score):
    flags = []
    status = "GENUINE"
    
    if keystroke_score < KEYSTROKE_THRESHOLD:
        flags.append("Keystroke pattern mismatch")
        status = "SUSPICIOUS"
    
    if direction_score < DIRECTION_THRESHOLD:
        flags.append("Eye gaze pattern mismatch")
        status = "SUSPICIOUS"
    
    if len(flags) >= 2:
        status = "IMPOSTOR DETECTED"
    
    return status, flags

def save_video_to_file(video_data):
    video_binary = video_data.split(',')[1].encode('utf-8')
    video_bytes = base64.b64decode(video_binary)
    with open('captured_video.webm', 'wb') as video_file:
        video_file.write(video_bytes)

@app.route("/")
def index():
    return render_template('index.html')

@app.route("/mock",methods=['GET','POST'])
def home():
    if request.method == "GET":
        return render_template('mock.html')
    else:
        data = request.form
        Name = data.get('Name')
        reg_id = data.get('reg_id')
        email_id = data.get('email_id')
        screen_pixels = data.get('screen_pixels')
        screen_size = data.get('screen_size')
        cam_pixels = data.get('cam_pixels')
        frame_rate = data.get('frame_rate')
        
        question = get_random_question(reg_id)
        
        data = {
            'reg_id':reg_id,
            'Name':Name,
            'email_id':email_id,
            'screen_pixels':screen_pixels,
            'screen_size':screen_size,
            'cam_pixels':cam_pixels,
            'frame_rate':frame_rate,
            'question':question
        }
        
        data_df = pd.DataFrame({
            'reg_id':[reg_id],
            'Name':[Name],
            'email_id':[email_id],
            'screen_pixels':[screen_pixels],
            'screen_size':[screen_size],
            'cam_pixels':[cam_pixels],
            'frame_rate':[frame_rate],
            'question':[question]
        })
        data_df.to_csv('output/data.csv',mode='a',index=False,header=None)
        return render_template('mock.html',data=data)
        
@app.route("/predict_datapoint",methods=['GET','POST'])
def predict_datapoint():
    if request.method == "GET":
        return render_template('mock.html')
    else:
        if len(json.loads(request.form.get('jsonobject'))) == 0 or len(json.loads(request.form.get('jsonobject_dir'))) == 0:
            return jsonify({'result':"0. Invalid attempt"})
            
        logging.info(request.files['video'])
        logging.info(request.files['video'].stream.read())
        logging.info(request.files['screen'])
        logging.info(request.files['screen'].stream.read())
        
        mode = str(request.form.get('mode')).strip("\"")
        
        data = CustomData(
            jsonobject = request.form.get('jsonobject'),
            jsonobject_dir = request.form.get('jsonobject_dir'),
            jsonobject_landmark1 = request.form.get('jsonobject_landmark1'),
            jsonobject_landmark2 = request.form.get('jsonobject_landmark2'),
            jsonobject_dataset = request.form.get('jsonobject_dataset'),
            text = request.form.get('text'),
            video = request.files['video'],
            screen = request.files['screen'],
            mode = mode
        )
        
        request.files['video'].save('video1.webm')
        request.files['screen'].save('screen1.webm')
        prediction_df,direction_df = data.get_data_as_data_frame()
        
        print(prediction_df)
        
        logging.info(request.form.get('jsonobject_dir'))
        logging.info(request.form.get('jsonobject'))
        logging.info(request.form.get('text'))
        
        predict_pipeline = PredictPipeline()
        prediction = predict_pipeline.predict(prediction_df)
        prediction_direction = predict_pipeline.predict_dir(direction_df,mode)
        
        try:
            keystroke_score = float(prediction[0])
            direction_score = float(prediction_direction)
            
            status, flags = detect_impersonation(keystroke_score, direction_score)
            
            result_text = f"Score: {keystroke_score:.2f} | Direction: {direction_score:.2f} | Status: {status}"
            if flags:
                result_text += f" ({', '.join(flags)})"
            
            score_display = f"{keystroke_score:.6f}"
            
            return jsonify({
                'result': result_text,
                'score': score_display,
                'status': status
            })
                
        except Exception as e:
            logging.error(f"Error formatting result: {e}")
            result_text = f"{prediction[0]}-------------{prediction_direction}"
            status = "ERROR"
            
            return jsonify({'result': result_text})      

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True, threaded=False)
















































