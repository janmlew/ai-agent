import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python command to execute a .py file with specified arguments in a directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Working directory path for the .py file to run",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the .py file to run",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Arguments to change the behavior of the Python interpreter that runs the file"
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_dir]
        if args:
            command.extend(args)

        completed_process = subprocess.run(args=command, cwd=working_directory, capture_output=True, text=True,timeout=30)

        output_parts = []
        if completed_process.stdout:
            output_parts.append(f"STDOUT: {completed_process.stdout}")
        if completed_process.stderr:
            output_parts.append(f"STDERR: {completed_process.stderr}")
        if completed_process.returncode != 0:
            output_parts.append(f"Process exited with code {completed_process.returncode}")
        if not output_parts:
            return "No output produced"
        return "\n".join(output_parts)
    
    except Exception as e:
        return f"Error: executing Python file: {e}"

