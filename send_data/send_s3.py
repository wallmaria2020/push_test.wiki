import subprocess
import argparse
import os
import sys
import numpy as np
import boto3

def watch_s3():
    accesskey = "AKIASOBPM4L4WRVDV22J"
    secretkey = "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"
    region = "us-west-2"
    bucket_name = "image-zip"
    s3 = boto3.resource('s3', aws_access_key_id=accesskey, aws_secret_access_key=secretkey, region_name=region)
    mybucket = s3.Bucket('image-zip')
    for object in mybucket.objects.all():
        print(object)

def upload_s3(zip_file, zip_filename):
    accesskey = "AKIASOBPM4L4WRVDV22J"
    secretkey = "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"
    region = "us-west-2"
    bucket_name = "image-zip"
    storage_class = 'ONEZONE_IA'

    s3 = boto3.client('s3', aws_access_key_id=accesskey, aws_secret_access_key=secretkey, region_name=region)
    s3.upload_file(zip_file ,bucket_name, zip_filename, ExtraArgs = {'StorageClass': 'STANDARD_IA'})

def main(path, server_name):
    if not os.path.exists(path):
        print('Invalid Path')
        sys.exit()

    data = open(path, "r")
    lines = data.read().split('\n')
    for line in lines:
        if not os.path.exists(line):
            print(line+'does not exist.')
            continue

        # path
        replaced_line = line.replace('/', '@')
        data_server_path = 'ubuntu@54.184.91.31:~/DATA_SET/todo/' + server_name
        rand = np.random.randint(10000)
        rand = '{:0=4}'.format(rand)
        zippath = server_name + '@' + replaced_line  + '@' + rand + '.zip'
        destination = 'send_data_completed'
        print(zippath)
        if not os.path.exists(destination):
            subprocess.run(['mkdir', destination])


        # COMMAND
        subprocess.run(['zip','-r',zippath,line])
        upload_s3(zippath, zippath)
        subprocess.run(['scp','-r',zippath,data_server_path])
        subprocess.run(['rm', zippath])
        subprocess.run(['mv', line, destination])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', default='send_data_list.txt', help='directory')
    parser.add_argument('--server_name')
    args = parser.parse_args()
    main(args.path, args.server_name)