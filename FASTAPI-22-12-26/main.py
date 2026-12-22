from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel
LMAO = str
class Student(BaseModel):
    name: LMAO
    email: LMAO
    course : LMAO

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root", # user apla wala tak
        password="patil301204", # password apla wala tak
        database="fastapi" # database apla wala tak
    )
    return connection

app = FastAPI()

@app.get("/")
def root():
    return { "message" : "server running"}

@app.get("/health")
def health():
    try:
        db = get_db_connection()
        if db.is_connected():
            db.close()
            return { "message": "OK", "db" : "connected"}
        
    except mysql.connnector.Error as e:
        return { "message": "error", "error": str(e)}
        
    return { "health": "OK", "db": "disconnected"}


@app.post("/students", status_code=201)
def insert_student(student: Student):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        query = """
INSERT INTO Students (name, email, course) VALUES (%s, %s, %s)
"""
        cursor.execute(query, (student.name, student.email, student.course))
        connection.commit()
        connection.close()
        return { "message" : "created", "student_id" : cursor.lastrowid}
    except mysql.connector.Error as e:
        return { "message" : "error", "error": str(e)}


@app.get("/students")
def get_all_students():
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        query = "select * from students"
        cursor.execute(query)
        students=  cursor.fetchall()
        cursor.close()
        connection.close()

        return { "message" : "OK", "data" : students}
    except Exception as e:
        return { "message": "error", "error": str(e)}


@app.get("/students/{student_id}")
def get_student(student_id : int):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        query = "SELECT * FROM students WHERE id = %s"
        cursor.execute(query, (student_id,))

        student = cursor.fetchone()
        cursor.close()
        connection.close()

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="student not found"
            )
        return { "message": "OK", "data": student}
    except HTTPException as e:
        raise e
    except Exception as e:
        return { "message" : "error", "error" : str(e)}

@app.put("/students/{student_id}")
def update_student(student_id : int, std : Student):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        query = """
UPDATE students SET name=%s, email=%s WHERE id=%s"""
        cursor.execute(query, (std.name, std.email, student_id))
        updated_row = cursor.rowcount

        connection.commit()
        cursor.close()
        connection.close()

        if updated_row == 0:
            raise HTTPException(
                status_code=404,
                detail="student does not exist"
            )

        return { "message": "ok"}
    except Exception as e:
        return { "message" : "error", "error" : str(e)}

@app.delete("/students/{student_id}")
def delete_student(student_id : int):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("delete students where id = %s", (student_id,))
        deleted_rows = cursor.rowcount

        if deleted_rows == 0:
            raise HTTPException(
                status_code=404,
                detail="student not found"
            )
        return { "message" : "ok"}
    except HTTPException as e:
        raise e
    except Exception as e:
        return { "message" : "error", "error": str(e)}


# @app.patch("/students/{student_id}")
# def update_student_detail():
