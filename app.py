from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, StudentProfile, ProfessorProfile, Test, Question, Submission, Comment
import os
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///faculdade.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

db.init_app(app)

# Helper: role_required decorator (simple)
def role_required(role):
    def decorator(f):
        from functools import wraps
        @wraps(f)
        def wrapped(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('index'))
            user = User.query.get(session['user_id'])
            if not user or user.role != role:
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return wrapped
    return decorator

@app.route('/')
def index():
    counts = {
        'students': User.query.filter_by(role='student').count(),
        'professors': User.query.filter_by(role='professor').count(),
        'courses': 7
    }
    comments = Comment.query.order_by(Comment.created_at.desc()).limit(5).all()
    return render_template('index.html', counts=counts, comments=comments)

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    dob = data.get('dob')
    role = data.get('role')  # student | professor | admin
    extra = data.get('extra')  # course for students or professor course

    if User.query.filter_by(email=email).first():
        return jsonify({'status':'error','message':'Email já cadastrado'}), 400

    hashed = generate_password_hash(password)
    user = User(name=name, email=email, password=hashed, dob=dob, role=role)
    db.session.add(user)
    db.session.commit()

    if role == 'student':
        sp = StudentProfile(user_id=user.id, matricula=f"M{user.id:05d}", course=extra)
        db.session.add(sp)
    elif role == 'professor':
        pp = ProfessorProfile(user_id=user.id, course=extra)
        db.session.add(pp)
    db.session.commit()

    session['user_id'] = user.id
    return jsonify({'status':'ok','message':'Registrado com sucesso','role':role})

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password, password):
        return jsonify({'status':'error','message':'Credenciais inválidas'}), 401
    session['user_id'] = user.id
    return jsonify({'status':'ok','message':'Logado','role':user.role})

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/dashboard/student')
def dashboard_student():
    if 'user_id' not in session: return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    if not user or user.role != 'student': return redirect(url_for('index'))
    student = StudentProfile.query.filter_by(user_id=user.id).first()
    tests = Test.query.filter(Test.for_roles.in_(['student','all'])).all()
    return render_template('dashboard_student.html', user=user, student=student, tests=tests)

@app.route('/dashboard/teacher')
@role_required('professor')
def dashboard_teacher():
    user = User.query.get(session['user_id'])
    prof = ProfessorProfile.query.filter_by(user_id=user.id).first()
    students = StudentProfile.query.filter_by(course=prof.course).all()
    created_tests = Test.query.filter_by(creator_id=user.id).all()
    return render_template('dashboard_teacher.html', user=user, prof=prof, students=students, tests=created_tests)

@app.route('/dashboard/admin')
@role_required('admin')
def dashboard_admin():
    users = User.query.all()
    tests = Test.query.all()
    return render_template('dashboard_admin.html', users=users, tests=tests)

@app.route('/teacher/create_test', methods=['GET','POST'])
@role_required('professor')
def teacher_create_test():
    if request.method == 'GET':
        return render_template('teacher_create_test.html')
    data = request.json
    subject = data.get('subject')
    ai_engine = data.get('ai_engine')  # 'groq' in spec
    questions = []
    for i in range(1,21):
        q = f"Questão {i}: Explique o tópico {subject} (alternativas: A,B,C,D)"
        questions.append({'text':q,'choices':['A','B','C','D'],'answer':'A'})
    test = Test(title=f"Prova - {subject}", creator_id=session['user_id'], for_roles='student', subject=subject, created_at=datetime.utcnow())
    db.session.add(test); db.session.commit()
    for idx, q in enumerate(questions, start=1):
        question = Question(test_id=test.id, text=q['text'], choices=','.join(q['choices']), correct=q['answer'])
        db.session.add(question)
    db.session.commit()
    return jsonify({'status':'ok','message':'Prova criada','test_id':test.id})

@app.route('/test/<int:test_id>', methods=['GET','POST'])
def take_test(test_id):
    if 'user_id' not in session: return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    test = Test.query.get_or_404(test_id)
    questions = Question.query.filter_by(test_id=test.id).all()
    if request.method == 'GET':
        return render_template('take_test.html', test=test, questions=questions)
    answers = request.json.get('answers', {})
    score = 0
    total = len(questions)
    for q in questions:
        selected = answers.get(str(q.id))
        if selected and selected == q.correct:
            score += 1
    sub = Submission(test_id=test.id, student_id=user.id, answers=str(answers), score=score, submitted_at=datetime.utcnow())
    db.session.add(sub); db.session.commit()
    return jsonify({'status':'ok','score':score,'total':total})

@app.route('/comment', methods=['POST'])
def post_comment():
    data = request.json
    text = data.get('text')
    user_id = session.get('user_id')
    c = Comment(user_id=user_id, text=text)
    db.session.add(c); db.session.commit()
    return jsonify({'status':'ok','comment_id':c.id})

@app.route('/comments')
def comments_page():
    likes = Comment.like_count()
    dislikes = Comment.dislike_count()
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return render_template('comments.html', likes=likes, dislikes=dislikes, comments=comments)

if __name__ == '__main__':
    app.run(debug=True)
