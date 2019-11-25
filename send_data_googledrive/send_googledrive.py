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
    dirname = str(dir_path).split('/')[-1]
    print(dirname)
    google_dir = drive.CreateFile({'title':dirname,
        'mimeType':'application/vnd.google-apps.folder',
        'parents':[{'id': parents_id}]})

    google_dir.Upload()
    google_id = google_dir['id']
    # print(google_id)
    path_list = glob.glob(dir_path+'/*')
    dir_list = [f for f in path_list if os.path.isdir(f)]
    file_list = [f for f in path_list if os.path.isfile(f)]
    for mfile in file_list:
        # print(mfile)
        
        mfilename = str(mfile).split('/')[-1]
        print('sending: '+mfile)
        gfile = drive.CreateFile({'title':mfilename,
            'parents':[{'id':google_id}]})
        gfile.SetContentFile(mfile)
        # print(gfile)
        try:
            gfile.Upload()
        except ApiRequestError as e:
            print('Because file is empty, failed sending: '+mfile)
            print(e)
        
    
    for mdir in dir_list:
        send_google(mdir, google_id)
    

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dir_name', type=str, default='./send_tmp')
    parser.add_argument('--google_dir_name', type=str, default='AWS')
    global opt
    opt = parser.parse_args()
    print(opt)

    gauth = GoogleAuth()
    gauth.CommandLineAuth()
    global drive
    drive = GoogleDrive(gauth)

    parents_dir = drive.ListFile({'maxResults':1, 'q': 'title="'+opt.google_dir_name+'" and mimeType="application/vnd.google-apps.folder"'}).GetList()
    # print(parents_dir)['title']
    # print(parents_dir['mimeType'])
    if len(parents_dir) is 0:
        print(opt.google_dir_name + 'does not exist in Google Drive.')
        sys.exit()
    else:
        parents_id = parents_dir[0]['id']
        send_google(opt.dir_name, parents_id)
