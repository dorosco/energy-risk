
# app.py
import tornado.ioloop
import tornado.web
import json
import jwt
import bcrypt
from datetime import datetime, timedelta
from database import Database
from dotenv import load_dotenv
import os

load_dotenv()

leido = os.getenv('DB_PASSWORD')
print("El password de la Base de Datos es:")
print(leido)
db = Database()

class BaseHandler(tornado.web.RequestHandler):
    def set_default_headers(self):
        self.set_header("Access-Control-Allow-Origin", "*")
        self.set_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.set_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    
    def options(self):
        self.set_status(204)
        self.finish()

    def get_current_user(self):
        auth_header = self.request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
        
        token = auth_header.split(' ')[1]
        try:
            #payload = jwt.decode(token, os.getenv('JWT_SECRET'), algorithms=["HS256"])
            payload = jwt.decode(token, 'your_secret_key', algorithms=["HS256"])
            return payload.get('user_id')
        except:
            return None

class RegisterHandler(BaseHandler):
    def post(self):
        data = json.loads(self.request.body)
        username = data.get('username')
        password = data.get('password')

        if not username or not password:
            self.set_status(400)
            self.write({"error": "Username and password are required"})
            return

        existing_user = db.get_user_by_username(username)
        if existing_user:
            self.set_status(400)
            self.write({"error": "Username already exists"})
            return

        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        user = db.create_user(username, password_hash)
        
        self.write({"message": "User registered successfully", "user_id": user['id']})

class LoginHandler(BaseHandler):
    def post(self):
        data = json.loads(self.request.body)
        username = data.get('username')
        password = data.get('password')

        user = db.get_user_by_username(username)
        if not user or not bcrypt.checkpw(
            password.encode('utf-8'), 
            bytes(user['password_hash'])
        ):
            self.set_status(401)
            self.write({"error": "Invalid credentials"})
            return

#        token = jwt.encode({
#            'user_id': user['id'],
#            'exp': datetime.utcnow() + timedelta(hours=24)
#        }, os.getenv('JWT_SECRET'), algorithm="HS256")

        token = jwt.encode({
            'user_id': user['id'],
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, 'your_secret_key', algorithm="HS256")

        self.write({"token": token})

class NotesHandler(BaseHandler):
    def get(self):
        user_id = self.get_current_user()
        if not user_id:
            self.set_status(401)
            self.write({"error": "Unauthorized"})
            return
        
        notes = db.get_notes_by_user(user_id)
        self.write(json.dumps(notes, default=str))
    
    def post(self):
        user_id = self.get_current_user()
        if not user_id:
            self.set_status(401)
            self.write({"error": "Unauthorized"})
            return

        data = json.loads(self.request.body)
        text = data.get('text')
        
        if not text:
            self.set_status(400)
            self.write({"error": "Note text is required"})
            return

        note = db.create_note(user_id, text)
        self.write(json.dumps(note, default=str))

def make_app():
    return tornado.web.Application([
        (r"/api/register", RegisterHandler),
        (r"/api/login", LoginHandler),
        (r"/api/notes", NotesHandler),
    ])

if __name__ == "__main__":
    app = make_app()
    app.listen(8888)
    tornado.ioloop.IOLoop.current().start()
