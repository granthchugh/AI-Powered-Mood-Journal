from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from datetime import datetime
import pickle
import os

#FLASK SETUP INITIALISATION

app= Flask(__name__)
app.secret_key='supersecretkey'

#DATABASE SETUP
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///mood_journal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
db= SQLAlchemy(app)
bcrypt= Bcrypt(app)

#LOADING EMOTION DETECTION MODEL

with open('emotion_model.pkl',"rb") as f:
    emotion_model =pickle.load(f)

#DATABASE MODELS
class User(db.Model):
    id= db.Column(db.integer, primary_key=True)
    username= db.Column(db.string(50), unique=True, nullable=False)
    email= db.Column(db.string(100), unique=True, nullable=False)
    password=db.Column(db.string(200), nullable=False)
class JournalEntry(db.Model):
    id=db.Column(db.integer, primary_key=True)
    user_id= db.column(db.integer, db.ForeignKey('user.id'))
    content=db.Column(db.Text, nullable=False)
    emotion= db.Column(db.string(50), nullable=False)
    date= db.Column(db.DateTime, default=datetime.utcnow)

#SETTING UP ROUTES
@app.route('/')
def home():
    if 'user_if'not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form['username']
        email=request.form['email']
        password=request.form['password']
        hashed_password=bcrypt.generate_password_hash(password).decode('utf-8')
        new_user= User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.','success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method =='POST':
        email= request.form['email']
        password= request.form['password']
        user= User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            session['user_id']= user.id
            flash('Welcome Back!','success')
            return redirect(url_for('home'))
        else:
            flash('Invalid Credentials. Please try again.','danger')
        return render_template('login.html')
    
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('login'))

#JOURNAL ENTRY ROUTE

@app.route('add', methods=['POST'])
def add_entry():
    if 'user_id'not in session:
        return redirect(url_for('login'))
    
    content =request.form['content']
    #Predicting emotion
    emotion= emotion_model.predict([content])[0]

    entry= JournalEntry(user_id=session['user_id'], content=content, emotion=emotion)
    db.session.add(entry)
    db.session.comit()

    flash(f"Entry added! Your detached mood:{emotion}",'succcess')
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    if 'user_id'not in session:
        return redirect(url_for('login'))
    entries= JournalEntry.quey.filter_by(user_id=session['user_id']).order_by(JournalEntry.date.desc()).all()
    return render_template('dashboard.html', entries=entries)

#RUNNING THE APP(main function)

if __name__=='__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)