import os
import sys
import subprocess
import shutil

# Constants
ADB_PATH = "adb"
DEVICE_PATH = "/storage/emulated/0/Android/data/com.example.codeeditor/files"
LOCAL_PATH = "temp_code"
SUPPORTED_EXTENSIONS = [".java", ".kt", ".py", ".c", ".cpp"]

def pull_file(filename):
    os.makedirs(LOCAL_PATH, exist_ok=True)
    remote_file = f"{DEVICE_PATH}/{filename}"
    local_file = os.path.join(LOCAL_PATH, filename)
    result = subprocess.run([ADB_PATH, "pull", remote_file, local_file], capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ Failed to pull file:", result.stderr)
        sys.exit(1)
    print(f"✅ Pulled {filename} to {local_file}")
    return local_file

def compile_and_run(filepath):
    ext = os.path.splitext(filepath)[1]
    if ext == ".py":
        subprocess.run(["python", filepath])
    elif ext == ".java":
        subprocess.run(["javac", filepath])
        class_name = os.path.splitext(os.path.basename(filepath))[0]
        subprocess.run(["java", "-cp", LOCAL_PATH, class_name])
    elif ext == ".kt":
        jar_path = os.path.join(LOCAL_PATH, "output.jar")
        subprocess.run(["kotlinc", filepath, "-include-runtime", "-d", jar_path])
        subprocess.run(["java", "-jar", jar_path])
    elif ext == ".c":
        exe_path = os.path.join(LOCAL_PATH, "a.exe")
        subprocess.run(["gcc", filepath, "-o", exe_path])
        subprocess.run([exe_path])
    elif ext == ".cpp":
        exe_path = os.path.join(LOCAL_PATH, "a.exe")
        subprocess.run(["g++", filepath, "-o", exe_path])
        subprocess.run([exe_path])
    else:
        print("❌ Unsupported file type.")

def main():
    if len(sys.argv) != 2:
        print("Usage: python run_android_code.py <filename>")
        sys.exit(1)

    filename = sys.argv[1]
    if not any(filename.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
        print("❌ Unsupported file extension.")
        sys.exit(1)

    local_file = pull_file(filename)
    compile_and_run(local_file)

    # Clean up
    shutil.rmtree(LOCAL_PATH)

if __name__ == "__main__":
    main()
