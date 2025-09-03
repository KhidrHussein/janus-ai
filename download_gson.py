import os
import urllib.request
import shutil

def download_gson():
    """Download the Gson library for JSON processing in Java tests."""
    gson_url = "https://repo1.maven.org/maven2/com/google/code/gson/gson/2.10.1/gson-2.10.1.jar"
    lib_dir = os.path.join(os.path.dirname(__file__), "lib")
    os.makedirs(lib_dir, exist_ok=True)
    
    gson_path = os.path.join(lib_dir, "gson.jar")
    
    if not os.path.exists(gson_path):
        print(f"Downloading Gson library to {gson_path}...")
        with urllib.request.urlopen(gson_url) as response, open(gson_path, 'wb') as out_file:
            shutil.copyfileobj(response, out_file)
        print("Download complete!")
    else:
        print("Gson library already exists.")
    
    return gson_path

if __name__ == "__main__":
    gson_path = download_gson()
    print(f"Gson library is available at: {gson_path}")
