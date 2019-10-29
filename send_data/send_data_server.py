import subprocess
import argparse
import os
import sys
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
        zip_name = server_name + replaced_line  + '_sample.zip'
        zip_dir_name = 'send_data_sample'
        zip_path = os.path.join(zip_dir_name, zip_name)
        destination = 'send_data_completed'
        print(zip_path)
        dir_list = glob.glob(line+'/*.png')
        dir_list.extend(glob.glob(line+'/*.jpg'))
        dir_list.extend(glob.glob(line+'/*.jpeg'))
        random.shuffle(dir_list)
        dir_list = dir_list[0:100]
        sample_dir = server_name + replaced_line
        if not os.path.exists('tmp_image/' + sample_dir):
            os.mkdir('tmp_image/' + sample_dir)
        for image_dir in dir_list:
            shutil.copy(image_dir, './tmp_image/'+sample_dir)
        if not os.path.exists(destination):
            subprocess.run(['mkdir', destination])
        if not os.path.exists(zip_dir_name):
            subprocess.run(['mkdir', zip_dir_name])
        

        # COMMAND
        subprocess.run(['zip', '-q', '-r', zip_path, 'tmp_image/'+sample_dir])
        subprocess.run(['scp'
            ,'-o', 'CheckHostIP=no'
            ,'-o', 'LogLevel=ERROR'
            ,'-o', 'StrictHostKeyChecking=no'
            ,'-o', 'UserKnownHostsFile=/dev/null'
            ,'-r', zip_path, data_server_path])
        subprocess.run(['rm', '-r', 'tmp_image'])
        #subprocess.run(['rm', zip_path])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', default='send_data_list.txt', help='directory')
    parser.add_argument('--server_name', default='waifu2x_x')
    parser.add_argument('--ip_adress', default='35.160.253.189')
    args = parser.parse_args()
    main(args.path, args.server_name, args.ip_adress)
