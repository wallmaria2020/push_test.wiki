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

def get_id(drive, path):
    path_list = list(os.path.split(path))
    while path_list[0] != "":
        path_list = list(os.path.split(path_list[0])) + path_list[1:]
    
    path_list = path_list[1:]
    path_length = len(path_list)
    
    type = "file"
    if os.path.splitext(path_list[-1])[1] == "":
        type = "dir"
    
    target_id = "root"
    searched_path = ""
    for i, name in enumerate(path_list):
        parents_query = ''
        if target_id != "root":
            parents_query = ' and "%s" in parents' % (target_id)
        
        query = 'title="%s" and mimeType="application/vnd.google-apps.folder"' % (name)
        if i == path_length - 1 and type == "file":
            query = 'title="%s"' % (name)
        
        parents_dir = get_drive_files(drive, query + parents_query + ' and trashed=false')
        searched_path = os.path.join(searched_path, name)
        if len(parents_dir) is 0:
            print(searched_path + ' does not exist in Google Drive.')
            return None, None, None
        else:
            target_id = parents_dir[0]['id']
            parents_id = parents_dir[0]['parents'][0]['id']        
    return target_id, type, parents_id

def get_drive_files(drive, query):
    f = drive.ListFile({'q': query,
                        'corpora': "drive",
                        'driveId': "0AGFWhUXxvMjcUk9PVA",
                        'includeItemsFromAllDrives': "true",
                        'supportsAllDrives': "true"
                        }).GetList()
    return f
    
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=str)
    args = parser.parse_args()
    
    gauth = GoogleAuth()
    gauth.CommandLineAuth()
    drive = GoogleDrive(gauth)
    
    file_id = get_id(drive, args.path)
    print("find : ", file_id)
