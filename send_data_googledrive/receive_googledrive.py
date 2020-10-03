from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive
from pydrive.files import ApiRequestError
import os
import sys
import json
import glob
import shutil
import argparse
from urllib.error import HTTPError
import pprint
from search_googledrive import get_id, get_drive_files

def receive_google(dir_path, target_id, parents_id, type, tab=0):
    target = drive.CreateFile({'id': target_id})
    print("\t" * tab + "[%s]%s" % (type, target["title"]))
    if type == "file":
        target.GetContentFile(os.path.join(dir_path, target["title"]))
    else:
        new_dir_path = os.path.join(dir_path, target["title"])
        os.makedirs(new_dir_path, exist_ok=True)
        contents = get_drive_files(drive, '"%s" in parents' % (target_id))
        for content in contents:
            type = "file"
            if os.path.splitext(content["title"])[1] == "":
                type = "dir"
            receive_google(new_dir_path, content["id"], target["id"], type, tab+1)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--google_drive_path', type=str, default='Dev-Data')
    parser.add_argument('--local_dir_name', type=str, default='.')
    global opt
    opt = parser.parse_args()
    
    os.makedirs(opt.local_dir_name, exist_ok=True)
    
    gauth = GoogleAuth()
    gauth.CommandLineAuth()
    global drive
    drive = GoogleDrive(gauth)
    
    target_id, type, parents_id = get_id(drive, opt.google_drive_path)
    
    receive_google(opt.local_dir_name, target_id, parents_id, type, tab=0)
