from database import SessionLocal
from user_service import UserService
from models import Course
import os

def create_sample_data():
    """Cria dados de exemplo no banco de dados"""
    db = SessionLocal()
    user_service = UserService(db)
    
    try:
        # Criar usuário de exemplo
        print("Criando usuário de exemplo...")
        user = user_service.create_user(
            username="joao.silva",
            password="123456",
            first_name="João",
            last_name="Silva",
            personal_email="joao.pessoal@gmail.com",
            university_email="joao.silva@universidade.edu.br"
        )
        print(f"Usuário criado: {user.username}")
        
        # Adicionar mais um email ao usuário
        user_service.add_email_to_user(
            user.id, 
            "joao.trabalho@empresa.com", 
            "personal"
        )
        print("Email adicional adicionado")
        
        # Criar cursos de exemplo
        print("Criando cursos de exemplo...")
        
        courses_data = [
            {
                "title": "Introdução à Programação",
                "description": "Aprenda os conceitos básicos de programação com Python",
                "instructor_id": user.id
            },
            {
                "title": "Desenvolvimento Web",
                "description": "Crie aplicações web modernas com HTML, CSS e JavaScript",
                "instructor_id": user.id
            },
            {
                "title": "Banco de Dados",
                "description": "Fundamentos de modelagem e consultas em bancos de dados",
                "instructor_id": user.id
            },
            {
                "title": "Machine Learning",
                "description": "Introdução ao aprendizado de máquina e inteligência artificial",
                "instructor_id": user.id
            }
        ]
        
        for course_data in courses_data:
            course = Course(**course_data)
            db.add(course)
        
        db.commit()
        print("Cursos criados com sucesso!")
        
        # Inscrever usuário em alguns cursos
        print("Inscrevendo usuário em cursos...")
        all_courses = db.query(Course).all()
        for course in all_courses[:2]:  # Inscrever nos primeiros 2 cursos
            user_service.enroll_in_course(user.id, course.id)
        
        print("Dados de exemplo criados com sucesso!")
        print(f"Usuário: {user.username}")
        print(f"Senha: 123456")
        print("Emails do usuário:")
        emails = user_service.get_user_emails(user.id)
        for email in emails:
            print(f"  - {email.email} ({email.email_type}) - {'Primário' if email.is_primary else 'Secundário'}")
        
    except Exception as e:
        print(f"Erro ao criar dados de exemplo: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()