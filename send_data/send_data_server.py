import subprocess
import argparse
import os
import sys
import numpy as np
import glob
import random
import shutil

def main(path, server_name, ip_adress):
    if not os.path.exists(path):
        print('Invalid Path')
        sys.exit()

    data = open(path, "r")
    lines = data.read().split('\n')
    for line in lines:
        if not os.path.exists(line):
            print(line+'does not exist.')
            continue
        if not os.path.exists('tmp_image'):
            os.mkdir('tmp_image')
        # path
        replaced_line = line.replace('/', '@')
        data_server_path = 'ubuntu@'+ip_adress+':~/DATA_SET/todo/'
        rand = np.random.randint(10000)
        rand = '{:0=4}'.format(rand)
        zippath = server_name + '@' + replaced_line  + '@' + rand + '.zip'
        destination = 'send_data_completed'
        print(zippath)
        dir_list = glob.glob(line+'/*')
        random.shuffle(dir_list)
        dir_list = dir_list[0:100]
        zip_dir = server_name + '@' + replaced_line
        if not os.path.exists('tmp_image/' + zip_dir):
            os.mkdir('tmp_image/' + zip_dir)
        for image_dir in dir_list:
            shutil.copy(image_dir, './tmp_image/'+zip_dir)
        if not os.path.exists(destination):
            subprocess.run(['mkdir', destination])
        

        # COMMAND
        subprocess.run(['zip','-r',zippath,'tmp_image/'+zip_dir])
        subprocess.run(['scp','-r',zippath,data_server_path])
        subprocess.run(['rm', '-r', 'tmp_image'])
        subprocess.run(['rm', zippath])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', default='send_data_list.txt', help='directory')
    parser.add_argument('--server_name', default='waifu2x_x')
    parser.add_argument('--ip_adress', default='35.160.253.189')
    args = parser.parse_args()
    main(args.path, args.server_name, args.ip_adress)