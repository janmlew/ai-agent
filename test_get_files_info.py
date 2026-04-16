import os


def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not os.path.isdir(target_dir):
            raise Exception(f'Error: "{directory}" is not a directory')
        if not valid_target_dir:
            raise Exception(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        
        for file in os.listdir(target_dir):
            print(f"- {file}: file_size={os.path.getsize(os.path.join(target_dir,file))} bytes, is_dir={os.path.isdir(os.path.join(target_dir,file))}")
    except Exception as err_message:
        print(err_message)


get_files_info("calculator", ".")
get_files_info("calculator", "pkg")
get_files_info("calculator", "/bin")
get_files_info("calculator", "../")
