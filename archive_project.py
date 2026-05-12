import zipfile
import os

def backup_project():
    zip_name = "Personal_Google_Backup_2026.zip"
    # Files/Folders we WANT to keep
    to_keep = ['app.py', 'scripts', 'source_docs', 'README.md', 'requirements.txt']
    
    with zipfile.ZipFile(zip_name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for item in to_keep:
            if os.path.isfile(item):
                zipf.write(item)
            elif os.path.isdir(item):
                for root, dirs, files in os.walk(item):
                    for file in files:
                        zipf.write(os.path.join(root, file))
    
    print(f"✅ Project archived to {zip_name}! You can now move this to Google Drive.")

if __name__ == "__main__":
    backup_project()