import os, json, sqlite3, uuid
from pathlib import Path
from datetime import datetime
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.feature_selection import mutual_info_classif
import joblib

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / 'data'
MODEL_DIR = BASE / 'models'
OUT_DIR = BASE / 'outputs'
for d in [DATA_DIR, MODEL_DIR, OUT_DIR]: d.mkdir(exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'clinical-cdss-demo-secret-key')
app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024
DB = BASE / 'instance' / 'clinical_cdss.db'
DEFAULT_DATASET = DATA_DIR / 'clinical_risk_dataset.csv'
ACTIVE_DATASET_META = DATA_DIR / 'active_dataset.json'
MODEL_PATH = MODEL_DIR / 'best_model.joblib'
METRICS_PATH = MODEL_DIR / 'metrics.json'
FEATURES_PATH = MODEL_DIR / 'feature_importance.json'

FEATURES = ['age','gender','bmi','systolic_bp','diastolic_bp','glucose','cholesterol','heart_rate',
            'smoking','diabetes_history','family_history','physical_activity','symptom_score']
NUMERIC = ['age','bmi','systolic_bp','diastolic_bp','glucose','cholesterol','heart_rate','symptom_score']
CATEGORICAL = ['gender','smoking','diabetes_history','family_history','physical_activity']
TARGET = 'risk_level'
ADMIN_EMAIL='admin@clinical.local'
ADMIN_PASSWORD='admin123'


def db_conn():
    con=sqlite3.connect(DB)
    con.row_factory=sqlite3.Row
    return con

def init_db():
    DB.parent.mkdir(exist_ok=True)
    con=db_conn(); cur=con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
      password TEXT NOT NULL, created_at TEXT NOT NULL)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS predictions(
      id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, patient_ref TEXT, mode TEXT,
      risk_level TEXT, confidence REAL, details TEXT, created_at TEXT NOT NULL,
      FOREIGN KEY(user_id) REFERENCES users(id))''')
    con.commit(); con.close()

def get_active_dataset():
    if ACTIVE_DATASET_META.exists():
        try:
            p=Path(json.loads(ACTIVE_DATASET_META.read_text())['path'])
            if p.exists(): return p
        except Exception: pass
    return DEFAULT_DATASET

def set_active_dataset(path):
    ACTIVE_DATASET_META.write_text(json.dumps({'path':str(path)}))

def validate_dataset(df, require_target=True):
    needed=FEATURES + ([TARGET] if require_target else [])
    missing=[c for c in needed if c not in df.columns]
    if missing: return False, 'Missing columns: ' + ', '.join(missing)
    return True, ''

def build_preprocessor():
    return ColumnTransformer([
      ('num', StandardScaler(), NUMERIC),
      ('cat', OneHotEncoder(handle_unknown='ignore'), CATEGORICAL)
    ])

def model_candidates():
    return {
      'Logistic Regression': LogisticRegression(max_iter=1200),
      'Decision Tree': DecisionTreeClassifier(max_depth=9, min_samples_leaf=3, random_state=42),
      'SVM': SVC(probability=True, kernel='rbf', C=3.0, gamma='scale', random_state=42),
      'Gradient Boosting (Proposed)': GradientBoostingClassifier(random_state=42),
      'Random Forest': RandomForestClassifier(n_estimators=260, max_depth=16, min_samples_leaf=2, random_state=42, class_weight='balanced')
    }

def train_all_models():
    df=pd.read_csv(get_active_dataset()).drop_duplicates().dropna(subset=FEATURES+[TARGET])
    ok,msg=validate_dataset(df,True)
    if not ok: raise ValueError(msg)
    X=df[FEATURES].copy(); y=df[TARGET].astype(str)
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.20,random_state=42,stratify=y)
    results={}; best_name=None; best_f1=-1; best_pipe=None; best_cm=None
    for name, model in model_candidates().items():
        pipe=Pipeline([('prep',build_preprocessor()),('model',model)])
        pipe.fit(X_train,y_train)
        pred=pipe.predict(X_test)
        acc=accuracy_score(y_test,pred); pre=precision_score(y_test,pred,average='weighted',zero_division=0)
        rec=recall_score(y_test,pred,average='weighted',zero_division=0); f1=f1_score(y_test,pred,average='weighted',zero_division=0)
        results[name]={'accuracy':round(acc*100,2),'precision':round(pre*100,2),'recall':round(rec*100,2),'f1':round(f1*100,2)}
        if f1>best_f1:
            best_f1=f1; best_name=name; best_pipe=pipe; best_cm=confusion_matrix(y_test,pred,labels=['Low','Medium','High']).tolist()
    joblib.dump(best_pipe,MODEL_PATH)
    payload={'results':results,'best_model':best_name,'confusion_matrix':best_cm,
             'labels':['Low','Medium','High'],'rows':len(df),'train_rows':len(X_train),'test_rows':len(X_test),
             'total_features':len(FEATURES),'trained_at':datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    METRICS_PATH.write_text(json.dumps(payload,indent=2))
    # Mutual information rankings from a simple encoded frame
    temp=X.copy()
    temp['gender']=temp['gender'].map({'Male':1,'Female':0}).fillna(0)
    for c in ['smoking','diabetes_history','family_history']:
        temp[c]=temp[c].map({'Yes':1,'No':0}).fillna(0)
    temp['physical_activity']=temp['physical_activity'].map({'Low':0,'Moderate':1,'High':2}).fillna(1)
    y_num=y.map({'Low':0,'Medium':1,'High':2}).fillna(0)
    mi=mutual_info_classif(temp[FEATURES],y_num,random_state=42)
    ranks=sorted([{'feature':f,'score':round(float(s),4)} for f,s in zip(FEATURES,mi)],key=lambda x:x['score'],reverse=True)
    FEATURES_PATH.write_text(json.dumps(ranks,indent=2))
    return payload

def ensure_model():
    if not MODEL_PATH.exists(): train_all_models()
    return joblib.load(MODEL_PATH)

def predict_frame(frame):
    model=ensure_model()
    preds=model.predict(frame[FEATURES])
    probs=model.predict_proba(frame[FEATURES])
    classes=list(model.classes_)
    conf=[float(max(p))*100 for p in probs]
    return preds,conf,classes,probs

def login_required(role='user'):
    def deco(fn):
        from functools import wraps
        @wraps(fn)
        def wrapped(*args,**kwargs):
            if role=='admin' and not session.get('admin'):
                flash('Please login as admin.','warning'); return redirect(url_for('admin_login'))
            if role=='user' and not session.get('user_id'):
                flash('Please login first.','warning'); return redirect(url_for('login'))
            return fn(*args,**kwargs)
        return wrapped
    return deco

@app.context_processor
def inject_globals():
    return {'year':datetime.now().year}

@app.route('/')
def index(): return render_template('index.html')

@app.route('/register',methods=['GET','POST'])
def register():
    if session.get('user_id'):
        return redirect(url_for('user_dashboard'))
    name = ''
    email = ''
    if request.method=='POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        pwd = request.form.get('password', '')
        if len(name) < 2:
            flash('Please enter your full name (at least 2 characters).', 'danger')
            return render_template('register.html', name=name, email=email)
        if '@' not in email or '.' not in email.split('@')[-1]:
            flash('Please enter a valid email address.', 'danger')
            return render_template('register.html', name=name, email=email)
        if len(pwd) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html', name=name, email=email)
        try:
            con=db_conn()
            con.execute('INSERT INTO users(name,email,password,created_at) VALUES(?,?,?,?)',
               (name,email,generate_password_hash(pwd),datetime.now().isoformat(timespec='seconds')))
            con.commit()
            con.close()
            flash('Registration successful. Please login.','success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.','danger')
        except sqlite3.Error:
            flash('Unable to create account right now. Please try again.','danger')
    return render_template('register.html', name=name, email=email)

@app.route('/login',methods=['GET','POST'])
def login():
    if session.get('user_id'):
        return redirect(url_for('user_dashboard'))
    email = ''
    if request.method=='POST':
        email = request.form.get('email', '').strip().lower()
        pwd = request.form.get('password', '')
        if not email or not pwd:
            flash('Please enter both email and password.', 'danger')
            return render_template('login.html', email=email)
        try:
            con=db_conn()
            u=con.execute('SELECT * FROM users WHERE LOWER(email)=?',(email,)).fetchone()
            con.close()
            if u and check_password_hash(u['password'], pwd):
                session.clear()
                session['user_id']=u['id']
                session['user_name']=u['name']
                flash(f"Welcome back, {u['name']}.", 'success')
                next_url = request.args.get('next', '')
                if next_url.startswith('/user/'):
                    return redirect(next_url)
                return redirect(url_for('user_dashboard'))
            flash('Invalid email or password.','danger')
        except sqlite3.Error:
            flash('Unable to sign in right now. Please try again.','danger')
    return render_template('login.html', email=email)

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('index'))

@app.route('/user/dashboard')
@login_required('user')
def user_dashboard():
    con=db_conn(); total=con.execute('SELECT COUNT(*) c FROM predictions WHERE user_id=?',(session['user_id'],)).fetchone()['c']
    recent=con.execute('SELECT * FROM predictions WHERE user_id=? ORDER BY id DESC LIMIT 5',(session['user_id'],)).fetchall(); con.close()
    return render_template('user_dashboard.html',total=total,recent=recent)

@app.route('/user/predict',methods=['GET','POST'])
@login_required('user')
def predict_single():
    result=None
    if request.method=='POST':
        try:
            row={
              'age':int(request.form['age']),'gender':request.form['gender'],'bmi':float(request.form['bmi']),
              'systolic_bp':int(request.form['systolic_bp']),'diastolic_bp':int(request.form['diastolic_bp']),
              'glucose':int(request.form['glucose']),'cholesterol':int(request.form['cholesterol']),
              'heart_rate':int(request.form['heart_rate']),'smoking':request.form['smoking'],
              'diabetes_history':request.form['diabetes_history'],'family_history':request.form['family_history'],
              'physical_activity':request.form['physical_activity'],'symptom_score':int(request.form['symptom_score'])}
            frame=pd.DataFrame([row]); preds,conf,classes,probs=predict_frame(frame)
            risk=str(preds[0]); confidence=round(conf[0],2)
            # educational explanation, not treatment guidance
            flags=[]
            if row['systolic_bp']>=140: flags.append('elevated systolic BP input')
            if row['glucose']>=126: flags.append('elevated glucose input')
            if row['bmi']>=30: flags.append('higher BMI input')
            if row['smoking']=='Yes': flags.append('smoking status')
            if row['symptom_score']>=5: flags.append('higher symptom score')
            result={'risk':risk,'confidence':confidence,'flags':flags or ['No major rule-based flags from the selected demo fields.']}
            con=db_conn(); con.execute('INSERT INTO predictions(user_id,patient_ref,mode,risk_level,confidence,details,created_at) VALUES(?,?,?,?,?,?,?)',
              (session['user_id'],'Manual','Single',risk,confidence,json.dumps(row),datetime.now().isoformat(timespec='seconds'))); con.commit(); con.close()
        except Exception as e: flash(f'Prediction error: {e}','danger')
    return render_template('predict_single.html',result=result)

@app.route('/user/bulk',methods=['GET','POST'])
@login_required('user')
def bulk_predict():
    result_file=None; summary=None; preview=None
    if request.method=='POST':
        f=request.files.get('file')
        if not f or not f.filename.lower().endswith('.csv'):
            flash('Upload a valid CSV file.','danger'); return render_template('bulk_predict.html')
        try:
            df=pd.read_csv(f); ok,msg=validate_dataset(df,False)
            if not ok: raise ValueError(msg)
            preds,conf,_,_=predict_frame(df)
            out=df.copy(); out['predicted_risk_level']=preds; out['prediction_confidence']=np.round(conf,2)
            token=f'bulk_{session["user_id"]}_{uuid.uuid4().hex[:8]}.csv'; path=OUT_DIR/token; out.to_csv(path,index=False)
            counts=out['predicted_risk_level'].value_counts().to_dict(); summary={'total':len(out),'low':counts.get('Low',0),'medium':counts.get('Medium',0),'high':counts.get('High',0)}
            preview=out.head(20).to_dict('records'); result_file=token
            con=db_conn()
            for i,r in out.head(1000).iterrows():
                con.execute('INSERT INTO predictions(user_id,patient_ref,mode,risk_level,confidence,details,created_at) VALUES(?,?,?,?,?,?,?)',
                    (session['user_id'],str(r.get('patient_id',f'Row {i+1}')),'Bulk',str(r['predicted_risk_level']),float(r['prediction_confidence']),'{}',datetime.now().isoformat(timespec='seconds')))
            con.commit(); con.close()
            if len(out)>1000: flash('Bulk prediction completed. First 1,000 rows were stored in history; full result is available for download.','info')
        except Exception as e: flash(f'Bulk prediction failed: {e}','danger')
    return render_template('bulk_predict.html',result_file=result_file,summary=summary,preview=preview)

@app.route('/user/bulk/download/<name>')
@login_required('user')
def bulk_download(name):
    p=OUT_DIR/secure_filename(name)
    if not p.exists(): return 'File not found',404
    return send_file(p,as_attachment=True)

@app.route('/user/history')
@login_required('user')
def user_history():
    con=db_conn(); rows=con.execute('SELECT * FROM predictions WHERE user_id=? ORDER BY id DESC LIMIT 500',(session['user_id'],)).fetchall(); con.close()
    return render_template('history.html',rows=rows)

@app.route('/admin/login',methods=['GET','POST'])
def admin_login():
    if request.method=='POST':
        if request.form['email'].strip().lower()==ADMIN_EMAIL and request.form['password']==ADMIN_PASSWORD:
            session.clear(); session['admin']=True; return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials.','danger')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout(): session.clear(); return redirect(url_for('index'))

@app.route('/admin/dashboard')
@login_required('admin')
def admin_dashboard():
    p=get_active_dataset(); df=pd.read_csv(p)
    con=db_conn(); users=con.execute('SELECT COUNT(*) c FROM users').fetchone()['c']; preds=con.execute('SELECT COUNT(*) c FROM predictions').fetchone()['c']; con.close()
    metrics=json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else None
    return render_template('admin_dashboard.html',dataset=p.name,rows=len(df),cols=len(df.columns),users=users,preds=preds,metrics=metrics)

@app.route('/admin/dataset',methods=['GET','POST'])
@login_required('admin')
def admin_dataset():
    if request.method=='POST':
        f=request.files.get('file')
        if not f or not f.filename.lower().endswith('.csv'): flash('Please upload a CSV file.','danger')
        else:
            try:
                df=pd.read_csv(f); ok,msg=validate_dataset(df,True)
                if not ok: raise ValueError(msg)
                path=DATA_DIR/('uploaded_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.csv'); df.to_csv(path,index=False); set_active_dataset(path)
                if MODEL_PATH.exists(): MODEL_PATH.unlink()
                flash(f'Dataset uploaded successfully: {len(df):,} rows. Retrain models before prediction.','success')
            except Exception as e: flash(str(e),'danger')
    p=get_active_dataset(); df=pd.read_csv(p); info={'name':p.name,'rows':len(df),'cols':len(df.columns),'missing':int(df.isna().sum().sum()),'duplicates':int(df.duplicated().sum()),'preview':df.head(10).to_html(classes='table table-striped table-sm',index=False)}
    return render_template('admin_dataset.html',info=info)

@app.route('/admin/preprocess')
@login_required('admin')
def admin_preprocess():
    p=get_active_dataset(); df=pd.read_csv(p); before=len(df); miss=int(df.isna().sum().sum()); dup=int(df.duplicated().sum())
    clean=df.drop_duplicates().copy()
    for c in NUMERIC+[TARGET]: clean=clean.dropna(subset=[c])
    for c in CATEGORICAL: clean[c]=clean[c].fillna(clean[c].mode().iloc[0] if not clean[c].mode().empty else 'Unknown')
    clean_path=DATA_DIR/'preprocessed_clinical_data.csv'; clean.to_csv(clean_path,index=False); set_active_dataset(clean_path)
    stats={'before':before,'after':len(clean),'missing_before':miss,'duplicates_removed':dup,'train':int(len(clean)*.8),'test':len(clean)-int(len(clean)*.8),'features':len(FEATURES)}
    return render_template('admin_preprocess.html',stats=stats)

@app.route('/admin/features')
@login_required('admin')
def admin_features():
    ranks=json.loads(FEATURES_PATH.read_text()) if FEATURES_PATH.exists() else []
    if not ranks:
        try: train_all_models(); ranks=json.loads(FEATURES_PATH.read_text())
        except Exception: pass
    return render_template('admin_features.html',ranks=ranks,selected=ranks[:8])

@app.route('/admin/train',methods=['GET','POST'])
@login_required('admin')
def admin_train():
    metrics=json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else None
    if request.method=='POST':
        try: metrics=train_all_models(); flash('All models trained successfully.','success')
        except Exception as e: flash(f'Training failed: {e}','danger')
    return render_template('admin_train.html',metrics=metrics)

@app.route('/admin/users')
@login_required('admin')
def admin_users():
    con=db_conn(); rows=con.execute('SELECT id,name,email,created_at FROM users ORDER BY id DESC').fetchall(); con.close(); return render_template('admin_users.html',rows=rows)

@app.route('/admin/history')
@login_required('admin')
def admin_history():
    con=db_conn(); rows=con.execute('''SELECT p.*,u.name user_name,u.email FROM predictions p LEFT JOIN users u ON p.user_id=u.id ORDER BY p.id DESC LIMIT 1000''').fetchall(); con.close(); return render_template('admin_history.html',rows=rows)

@app.errorhandler(413)
def too_large(e):
    flash('File too large. Maximum upload size is 25 MB.','danger'); return redirect(request.referrer or url_for('index'))

if __name__=='__main__':
    init_db()
    app.run(debug=True,host='127.0.0.1',port=5000)
