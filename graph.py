import matplotlib.pyplot as plt

def generate_graph(student):
    labels = ["Attendance", "Marks", "Assignment"]
    values = [
        student["attendance"],
        student["internal_marks"],
        student["assignment_score"]
    ]

    plt.bar(labels, values)
    plt.ylim(0, 100)
    plt.title("Student Performance Graph")
    plt.savefig("static/student_graph.png")
    plt.close()
