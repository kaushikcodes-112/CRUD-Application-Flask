from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy


#Initializing flask and sqlalchemy
app = Flask(__name__)

#Set up connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://postgres:mysecretpassword@localhost:5431/postgres'
app.config['SQLALCHEMY_TRACK_MODIFICATION']=False

db= SQLAlchemy(app)

class Student(db.Model):
    __tablename__ ='student'
    student_id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)

    def to_dict(self):
        return{
            "Student ID": self.student_id,
            "Student Name": self.student_name,
            "Age": self.age
        }
    
    @app.route('/')
    def home():
        return "Hello! This is the homepage:<br> To see student information, visit http:127.0.0.1:5000/students/getall"
    @app.route('/students/getall', methods=['GET'])
    def get_students():
        all_students = Student.query.all()  #gets all the rows from student table

        result =[s.to_dict() for s in all_students]

        return jsonify(result)
    
    @app.route('/students/postdata', methods=['POST'])
    def add_students():

        data = request.get_json()
        if not data:
            return jsonify({"message": "No data provided"}), 400 #page not found. url requested but not found
        
        new_student = Student(
            student_id=data['student_id'],
            student_name=data['student_name'],
            age=data['age']
        )
        try:
            db.session.add(new_student)
            db.session.commit()
            return jsonify({"message": "Student created successfully!", "student": new_student.to_dict()}), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({"error": str(e)}), 400
        
@app.route('/students/<int:id>', methods =['PUT'])
def update_students(id):
    student = Student.query.get(id) #finding the id

    if not student:
        return jsonify({'message':'No such student exists!'}), 404
    
    data = request.get_json() #requesting for the updation

    if data['student_id']!=id:
        return jsonify({'message': 'Input ID and URI mismatch'}),400

    if 'student_id' in  data:
        student.student_name = data['student_name']
    
    try:
        db.session.commit()
        return jsonify({"message": "Update Successful", "Student": student.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)})

@app.route('/students/<int:id>', methods =['DELETE'])
def del_students(id):
    student = Student.query.get(id)
    
    if not student:
        return """
        <pre style="font-family: monospace; font-weight: bold; color: red;">
        ***********************************
        * *
        * STUDENT NOT FOUND :(       *
        * *
        ***********************************
        </pre>
        """, 404
    try:
        db.session.delete(student)
        db.session.commit()
        return 'Table updated! Row deleted successfully', 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/students/<int:id>', methods =['PATCH'])
def patch_students(id):
    student = Student.query.get(id)
    #first we find the name of the student to whom we patch
    if not student:
        return "error: Name Not Found", 404
    
    data = request.get_json()

    if 'student_id' in data and data['student_id']!= id:
        return "error: Bad request", 400
    
    if 'student_name' in data:
        student.student_name = data['student_name']
    if 'age' in data:
        student.age = data['age']

    try:
        db.session.commit()
        return jsonify({'message': 'Patch successful!', 'student': student.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

if __name__ =='__main__':
    app.run(debug=True)