# utils/file_ops.py
def save_file_to_disk(file_obj, directory, filename):
    file_path = f"{directory}/{filename}"
    file_obj.stream.seek(0)
    with open(file_path, "wb") as f:
        f.write(file_obj.read())
    return file_path