import os
import shutil
from google import genai
from google.genai import types
from typing import List
from dotenv import load_dotenv

load_dotenv()

def find_files(extension: str, search_path: str = "C:\\Users\\Madhu kiran\\Documents"):
    found = []
    
    search_path = os.path.normpath(search_path)
    print(f"🔍 [ROBOT] Searching for {extension} in {search_path}...")
    
    if not os.path.exists(search_path):
        print(f"❌ Error: The path {search_path} does not exist.")
        return {"files": []}

    for root, dirs, files in os.walk(search_path):
        for file in files:
            if file.lower().endswith(extension.lower()):
                found.append(os.path.join(root, file))
    return {"files": found}

def move_files_to_folder(file_list: List[str], target_folder: str = "C:\\AllPDFs"):
    if not os.path.exists(target_folder):
        os.makedirs(target_folder)
    count = 0
    for f in file_list:
        if os.path.exists(f):
            try:
                shutil.move(f, os.path.join(target_folder, os.path.basename(f)))
                count += 1
            except Exception as e:
                print(f"⚠️ Could not move {f}: {e}")
    return {"status": f"Successfully moved {count} files."}


api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
	api_key = "AIzaSyDCUmH6LIBGqym70wim5MSV4BLmv8LiMqA"

client = genai.Client(api_key=api_key)

def run_robot(prompt):
    print("🤖 Robot is thinking...")
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite", 
            contents=prompt,
            config=types.GenerateContentConfig(tools=[find_files, move_files_to_folder])
        )

        if response.candidates[0].content.parts:
            found_any_tool = False
            for part in response.candidates[0].content.parts:
                if part.function_call:
                    found_any_tool = True
                    name = part.function_call.name
                    args = part.function_call.args
                    
                    print(f"⚙️ Robot Action: {name}")
                    
                    if name == "find_files":
                        res = find_files(**args)
                        file_count = len(res['files'])
                        print(f"✅ Robot found {file_count} file(s).")
                        
                        if file_count > 0 and "move" in prompt.lower():
                            status = move_files_to_folder(res['files'])
                            print(f"🚀 {status['status']}")
                        elif file_count == 0:
                            print("📂 No matching files were found.")
                            
                    elif name == "move_files_to_folder":
                        res = move_files_to_folder(**args)
                        print(f"✅ {res['status']}")
            
            if not found_any_tool:
                print("🤖 Gemini provided a text response instead of a tool action.")
                print(f"Response: {response.text}")
        else:
            print("🤖 Robot completed the thought without needing a tool.")

    except Exception as e:
        print(f"❌ ERROR: {e}")


if __name__ == "__main__":
    print("\n" + "="*40)
    print("🤖 GEMINI FILE ROBOT - ACTIVE")
    print("="*40)
    
    
    query = input("What should I do? (e.g., 'Find all PDFs'): ")
    
    if query.strip():
        run_robot(query)
    else:
        print("No command entered. Exiting...")
    
    input("\nPress Enter to close this window...")