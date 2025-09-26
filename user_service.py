from sqlalchemy.orm import Session
from models import User, UserEmail, Course, Enrollment, Notification
from typing import List, Optional
import hashlib
import secrets

class UserService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, username: str, password: str, first_name: str, last_name: str, 
                   personal_email: str, university_email: str = None) -> User:
        """Cria um novo usuário com emails pessoal e universitário"""
        
        # Verificar se username já existe
        if self.db.query(User).filter(User.username == username).first():
            raise ValueError("Username já existe")
        
        # Hash da senha
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Criar usuário
        user = User(
            username=username,
            password_hash=password_hash,
            first_name=first_name,
            last_name=last_name
        )
        
        self.db.add(user)
        self.db.flush()  # Para obter o ID do usuário
        
        # Adicionar email pessoal como primário
        personal_email_obj = UserEmail(
            user_id=user.id,
            email=personal_email,
            email_type='personal',
            is_primary=True,
            is_verified=False
        )
        self.db.add(personal_email_obj)
        
        # Adicionar email universitário se fornecido
        if university_email:
            university_email_obj = UserEmail(
                user_id=user.id,
                email=university_email,
                email_type='university',
                is_primary=False,
                is_verified=False
            )
            self.db.add(university_email_obj)
        
        self.db.commit()
        return user
    
    def add_email_to_user(self, user_id: int, email: str, email_type: str) -> UserEmail:
        """Adiciona um novo email a um usuário existente"""
        
        # Verificar se email já existe
        if self.db.query(UserEmail).filter(UserEmail.email == email).first():
            raise ValueError("Email já está em uso")
        
        # Verificar se usuário existe
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("Usuário não encontrado")
        
        # Criar novo email
        new_email = UserEmail(
            user_id=user_id,
            email=email,
            email_type=email_type,
            is_primary=False,
            is_verified=False
        )
        
        self.db.add(new_email)
        self.db.commit()
        return new_email
    
    def set_primary_email(self, user_id: int, email_id: int) -> bool:
        """Define um email como primário"""
        
        # Remover primário de todos os emails do usuário
        self.db.query(UserEmail).filter(
            UserEmail.user_id == user_id
        ).update({UserEmail.is_primary: False})
        
        # Definir novo email como primário
        email = self.db.query(UserEmail).filter(
            UserEmail.id == email_id,
            UserEmail.user_id == user_id
        ).first()
        
        if not email:
            raise ValueError("Email não encontrado para este usuário")
        
        email.is_primary = True
        self.db.commit()
        return True
    
    def get_user_emails(self, user_id: int) -> List[UserEmail]:
        """Retorna todos os emails de um usuário"""
        return self.db.query(UserEmail).filter(UserEmail.user_id == user_id).all()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Busca usuário por email"""
        user_email = self.db.query(UserEmail).filter(UserEmail.email == email).first()
        if user_email:
            return user_email.user
        return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Autentica usuário por username e senha"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        user = self.db.query(User).filter(
            User.username == username,
            User.password_hash == password_hash,
            User.is_active == True
        ).first()
        return user
    
    def enroll_in_course(self, user_id: int, course_id: int) -> Enrollment:
        """Inscreve usuário em um curso"""
        
        # Verificar se já está inscrito
        existing_enrollment = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id,
            Enrollment.course_id == course_id
        ).first()
        
        if existing_enrollment:
            raise ValueError("Usuário já está inscrito neste curso")
        
        # Criar nova inscrição
        enrollment = Enrollment(
            user_id=user_id,
            course_id=course_id
        )
        
        self.db.add(enrollment)
        self.db.commit()
        return enrollment
    
    def get_user_courses(self, user_id: int) -> List[Course]:
        """Retorna todos os cursos de um usuário"""
        enrollments = self.db.query(Enrollment).filter(
            Enrollment.user_id == user_id,
            Enrollment.status == 'active'
        ).all()
        
        return [enrollment.course for enrollment in enrollments]
    
    def send_notification_to_all_emails(self, user_id: int, course_id: int, 
                                      subject: str, message: str) -> List[Notification]:
        """Envia notificação para todos os emails do usuário"""
        
        user_emails = self.get_user_emails(user_id)
        notifications = []
        
        for user_email in user_emails:
            notification = Notification(
                user_id=user_id,
                email_id=user_email.id,
                course_id=course_id,
                subject=subject,
                message=message
            )
            self.db.add(notification)
            notifications.append(notification)
        
        self.db.commit()
        return notifications