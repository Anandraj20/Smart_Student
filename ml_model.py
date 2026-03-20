def predict_result(attendance, internal, assignment):
    avg = (attendance + internal + assignment) / 3

    if avg >= 75:
        return "Excellent"
    elif avg >= 60:
        return "Good"
    elif avg >= 40:
        return "Average"
    else:
        return "Poor"
