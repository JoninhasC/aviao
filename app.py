from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from database import get_db, SessionLocal
from user_service import UserService
from models import User, UserEmail, Course
import os

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'sua-chave-secreta-aqui')

def get_user_service():
    """Obtém instância do UserService"""
    db = SessionLocal()
    return UserService(db), db

@app.route('/')
def index():
    """Página inicial"""
    if 'user_id' in session:
        user_service, db = get_user_service()
        user = db.query(User).filter(User.id == session['user_id']).first()
        user_emails = user_service.get_user_emails(session['user_id'])
        user_courses = user_service.get_user_courses(session['user_id'])
        
        return render_template('dashboard.html', 
                             user=user, 
                             emails=user_emails, 
                             courses=user_courses)
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de novo usuário"""
    if request.method == 'POST':
        try:
            user_service, db = get_user_service()
            
            username = request.form['username']
            password = request.form['password']
            first_name = request.form['first_name']
            last_name = request.form['last_name']
            personal_email = request.form['personal_email']
            university_email = request.form.get('university_email', '')
            
            # Criar usuário
            user = user_service.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
                personal_email=personal_email,
                university_email=university_email if university_email else None
            )
            
            flash('Usuário criado com sucesso!', 'success')
            return redirect(url_for('login'))
            
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash('Erro ao criar usuário: ' + str(e), 'error')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login do usuário"""
    if request.method == 'POST':
        try:
            user_service, db = get_user_service()
            
            username = request.form['username']
            password = request.form['password']
            
            user = user_service.authenticate_user(username, password)
            
            if user:
                session['user_id'] = user.id
                session['username'] = user.username
                flash('Login realizado com sucesso!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Credenciais inválidas', 'error')
                
        except Exception as e:
            flash('Erro no login: ' + str(e), 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout do usuário"""
    session.clear()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('index'))

@app.route('/profile')
def profile():
    """Página de perfil do usuário"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_service, db = get_user_service()
    user = db.query(User).filter(User.id == session['user_id']).first()
    user_emails = user_service.get_user_emails(session['user_id'])
    
    return render_template('profile.html', user=user, emails=user_emails)

@app.route('/add_email', methods=['POST'])
def add_email():
    """Adiciona novo email ao usuário"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        user_service, db = get_user_service()
        
        email = request.form['email']
        email_type = request.form['email_type']
        
        user_service.add_email_to_user(session['user_id'], email, email_type)
        flash('Email adicionado com sucesso!', 'success')
        
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash('Erro ao adicionar email: ' + str(e), 'error')
    
    return redirect(url_for('profile'))

@app.route('/set_primary_email', methods=['POST'])
def set_primary_email():
    """Define email como primário"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        user_service, db = get_user_service()
        
        email_id = request.form['email_id']
        user_service.set_primary_email(session['user_id'], int(email_id))
        flash('Email primário alterado com sucesso!', 'success')
        
    except Exception as e:
        flash('Erro ao alterar email primário: ' + str(e), 'error')
    
    return redirect(url_for('profile'))

@app.route('/courses')
def courses():
    """Lista de cursos disponíveis"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_service, db = get_user_service()
    all_courses = db.query(Course).filter(Course.is_active == True).all()
    user_courses = user_service.get_user_courses(session['user_id'])
    user_course_ids = [course.id for course in user_courses]
    
    return render_template('courses.html', 
                         courses=all_courses, 
                         user_course_ids=user_course_ids)

@app.route('/enroll/<int:course_id>')
def enroll_course(course_id):
    """Inscreve usuário em um curso"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        user_service, db = get_user_service()
        user_service.enroll_in_course(session['user_id'], course_id)
        flash('Inscrição realizada com sucesso!', 'success')
        
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash('Erro na inscrição: ' + str(e), 'error')
    
    return redirect(url_for('courses'))

@app.route('/send_notification/<int:course_id>', methods=['POST'])
def send_notification(course_id):
    """Envia notificação para todos os emails do usuário"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        user_service, db = get_user_service()
        
        subject = request.form['subject']
        message = request.form['message']
        
        notifications = user_service.send_notification_to_all_emails(
            session['user_id'], course_id, subject, message
        )
        
        flash(f'Notificação enviada para {len(notifications)} email(s)!', 'success')
        
    except Exception as e:
        flash('Erro ao enviar notificação: ' + str(e), 'error')
    
    return redirect(url_for('courses'))

if __name__ == '__main__':
    app.run(debug=True)