import subprocess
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

def send_google(dir_path, parents_id):
    dirname = os.path.abspath(dir_path)
    dirname = os.path.basename(dirname)
    
    print("make new google drive dir : " + dirname)
    google_dir = drive.CreateFile({'title':dirname,
        'mimeType':'application/vnd.google-apps.folder',
        'parents':[{'id': parents_id}]})

    google_dir.Upload(param={'supportsAllDrives': True})
    google_id = google_dir['id']
    
    path_list = glob.glob(dir_path+'/*')
    dir_list = [f for f in path_list if os.path.isdir(f)]
    file_list = [f for f in path_list if os.path.isfile(f)]
    for mfile in file_list:
        mfilename = os.path.basename(mfile)
        print('sending : ' + mfile)
        gfile = drive.CreateFile({'title':mfilename,
            'parents':[{'id':google_id}]})
        gfile.SetContentFile(mfile)
        try:
            gfile.Upload(param={'supportsAllDrives': True})
        except ApiRequestError as e:
            print('Maybe the file is empty, failed to send : '+mfile)
            print(e)
    
    for mdir in dir_list:
        send_google(mdir, google_id)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dir_name', type=str, default='./send_tmp')
    parser.add_argument('--google_dir_name', type=str, default='Dev-Data')
    global opt
    opt = parser.parse_args()

    gauth = GoogleAuth()
    gauth.CommandLineAuth()
    global drive
    drive = GoogleDrive(gauth)

    parents_dir = drive.ListFile({'maxResults':1, 'q': 'title="'+opt.google_dir_name+'" and mimeType="application/vnd.google-apps.folder"', 'corpora': "drive", 'driveId': "0AGFWhUXxvMjcUk9PVA",'includeItemsFromAllDrives': "true",'supportsAllDrives': "true"}).GetList()
    
    if len(parents_dir) is 0:
        print(opt.google_dir_name + 'does not exist in Google Drive.')
        sys.exit()
    else:
        parents_id = parents_dir[0]['id']
        send_google(opt.dir_name, parents_id)
