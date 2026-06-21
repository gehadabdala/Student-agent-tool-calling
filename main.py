import json
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# tool 1 to get all students
def get_all_students():

    with open("students.json", "r") as f:
        return json.load(f)


# tool 2 to get a student by id
def get_student(student_id):

    with open("students.json", "r") as f:
        students = json.load(f)

    for student in students:
        if student["id"] == student_id:
            return student

    return "Student not found"


# tool 3 to add a new student
def add_student(name, gpa):

    with open("students.json", "r") as f:
        students = json.load(f)

    new_id = max(student["id"] for student in students) + 1
    new_student = {"id": new_id, "name": name, "gpa": gpa}

    students.append(new_student)

    with open("students.json", "w") as f:
        json.dump(students, f, indent=4)

    return new_student


# tool 4 to delete a student by id
def delete_student(student_id):

    with open("students.json", "r") as f:
        students = json.load(f)

    students = [s for s in students if s["id"] != student_id]

    with open("students.json", "w") as f:
        json.dump(students, f, indent=4)

    return "Deleted"


tools = [
    {
        "type": "function",
        "function": {
            "name": "add_student",
            "description": "Add a new student",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name of the student",
                    },
                    "gpa": {"type": "number", "description": "The GPA of the student"},
                },
                "required": ["name", "gpa"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_all_students",
            "description": "Get all students",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_student",
            "description": "Get a student by id",
            "parameters": {
                "type": "object",
                "properties": {
                    "student_id": {
                        "type": "integer",
                        "description": "The id of the student",
                    }
                },
                "required": ["student_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_student",
            "description": "Delete a student by id",
            "parameters": {
                "type": "object",
                "properties": {
                    "student_id": {
                        "type": "integer",
                        "description": "The id of the student",
                    }
                },
                "required": ["student_id"],
            },
        },
    },
]

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": "Add a student named Sara with GPA 3.8"}],
    tools=tools,
)

tool_call = response.choices[0].message.tool_calls[0]

print(tool_call)


function_name = tool_call.function.name

arguments = json.loads(tool_call.function.arguments)

print(function_name)
print(arguments)

available_tools = {
    "get_all_students": get_all_students,
    "get_student": get_student,
    "add_student": add_student,
    "delete_student": delete_student,
}

selected_tool = available_tools[function_name]

result = selected_tool(**arguments)

print("Result:")
print(result)

messages = [
    {"role": "user", "content": "Add a student named Sara with GPA 3.8"},
    {"role": "assistant", "tool_calls": response.choices[0].message.tool_calls},
    {"role": "tool", "tool_call_id": tool_call.id, "content": str(result)},
]

final_response = client.chat.completions.create(
    model="llama-3.3-70b-versatile", messages=messages
)

print(final_response.choices[0].message.content)
