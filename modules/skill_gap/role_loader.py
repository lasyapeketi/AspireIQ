import json

def load_roles(file_path):

    with open(file_path, "r") as file:
        roles = json.load(file)

    return roles