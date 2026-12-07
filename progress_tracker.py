import pandas as pd
import os

FILE_NAME = "student_progress.csv"

def save_progress(name, topic, score, total, percentage):

    new_record = pd.DataFrame([{
        "Student": name,
        "Topic": topic,
        "Score": score,
        "Total": total,
        "Percentage": percentage
    }])

    if os.path.exists(FILE_NAME):
        old_data = pd.read_csv(FILE_NAME)
        updated_data = pd.concat(
            [old_data, new_record],
            ignore_index=True
        )
    else:
        updated_data = new_record

    updated_data.to_csv(FILE_NAME, index=False)


def get_progress():

    if os.path.exists(FILE_NAME):
        return pd.read_csv(FILE_NAME)

    return pd.DataFrame()
