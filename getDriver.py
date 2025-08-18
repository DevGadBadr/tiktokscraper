import platform
import wget
import requests
import json
import zipfile
import os
import shutil
import subprocess

def get_version_via_com(filename):
    # Check the operating system
    if platform.system() == "Windows":
        from win32com.client import Dispatch
        parser = Dispatch("Scripting.FileSystemObject")
        try:
            version = parser.GetFileVersion(filename)
        except Exception:
            return None
    else:  # For Linux, we use a different method to get Chrome version
        try:
            version = subprocess.check_output([filename, '--version']).decode('utf-8').strip().split()[2]
        except Exception as e:
            # print(f"Error retrieving Chrome version: {e}")
            return None

    jsondata = requests.get('https://googlechromelabs.github.io/chrome-for-testing/known-good-versions-with-downloads.json')
    jsonDic = json.loads(jsondata.text)
    versions = jsonDic['versions']

    version = version[:3]

    for item in versions:
        if item['version'][:3] == version:
            actual_version = version
            # Select the appropriate download URL based on the OS
            if platform.system() == "Windows":
                download_url = item['downloads']['chromedriver'][4]['url']  # Assuming Windows is the 5th element
            elif platform.system() == "Linux":
                download_url = item['downloads']['chromedriver'][2]['url']  # Assuming Linux is the 2nd element
            break

    latest_driver_zip = wget.download(download_url, 'chromedriver.zip')
    with zipfile.ZipFile(latest_driver_zip, 'r') as zip_ref:
        extracted_folder = zip_ref.namelist()[0].split('/')[0]  # Get the name of the extracted folder
        zip_ref.extractall()  # Extract in the current folder or specify the destination folder path

    # Delete the zip file downloaded above
    os.remove(latest_driver_zip)

    # Move the chromedriver to the appropriate location
    if platform.system() == "Windows":
        shutil.move(f"./{extracted_folder}/chromedriver.exe", "./chromedriver.exe")
    else:  # On Linux, the file is usually named 'chromedriver' without '.exe'
        shutil.move(f"./{extracted_folder}/chromedriver", "./chromedriver")

    # Delete the folder that contained chromedriver
    shutil.rmtree(extracted_folder)

    return version


def getChromeDriver():
    content = os.listdir()
    if 'chromedriver' in content or 'chromedriver.exe' in content:
        pass
    else:
        if platform.system() == "Windows":
            paths = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                     r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]
        elif platform.system() == "Linux":
            paths = ["/usr/bin/google-chrome", "/usr/bin/chromium-browser", "/usr/bin/chromium"]

        version = list(filter(None, [get_version_via_com(p) for p in paths]))[0]
        print(version)
        get_version_via_com(version)
