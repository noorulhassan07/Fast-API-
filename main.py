from fastapi import FastAPI
from pydantic import BaseModel
from pyspark.sql import SparkSession
from pyspark.sql import Row

app = FastAPI(title="Student API")

students_data = [
    {"name": "Ali", "roll_number": 1, "course": "CS", "gpa": 3.8, "cgpa": 3.7, "year": 2025},
    {"name": "Sara", "roll_number": 2, "course": "EE", "gpa": 3.4, "cgpa": 3.5, "year": 2025},
    {"name": "Ahmed", "roll_number": 3, "course": "ME", "gpa": 3.2, "cgpa": 3.1, "year": 2024},
]

class Student(BaseModel):
    name: str
    roll_number: int
    course: str
    gpa: float
    cgpa: float
    year: int

spark = (
    SparkSession.builder
    .appName("HardcodedStudentAPI")
    .master("local[*]")
    .getOrCreate()
)
spark_df = spark.createDataFrame([Row(**s) for s in students_data])
spark_df.createOrReplaceTempView("students")


@app.get("/students")
def get_students():
    df = spark.sql("SELECT * FROM students")
    return df.toPandas().to_dict(orient="records")


@app.post("/students")
def add_student(student: Student):
    global spark_df
    new_df = spark.createDataFrame([Row(**student.dict())])
    spark_df = spark_df.union(new_df)
    spark_df.createOrReplaceTempView("students")
    return {"message": "Student added successfully", "student": student.dict()}


@app.get("/students/summary")
def students_summary():
    summary_df = spark.sql("""
        SELECT course, COUNT(*) AS total_students, ROUND(AVG(gpa),2) AS avg_gpa
        FROM students
        GROUP BY course
    """)
    return summary_df.toPandas().to_dict(orient="records")
