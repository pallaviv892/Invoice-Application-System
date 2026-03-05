import pandas as pd
from fastapi import UploadFile

def import_csv(file: UploadFile):
    df = pd.read_csv(file.file)
    return df.to_dict()