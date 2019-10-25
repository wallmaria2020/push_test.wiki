import argparse
import boto3
import os
import subprocess
from botocore.exceptions import ClientError
import sys


def inject_run(cmd, dry_run):
    if dry_run:
        print(' '.join(cmd))
    else:
        subprocess.run(cmd)


def upload_s3(zip_file, zip_filename):
    accesskey = "AKIASOBPM4L4WRVDV22J"
    secretkey = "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"
    region = "us-west-2"
    bucket_name = "image-zip"

    s3 = boto3.client('s3', aws_access_key_id=accesskey, aws_secret_access_key=secretkey, region_name=region)
    try:
        s3.upload_file(zip_file ,bucket_name, 'home/'+zip_filename, ExtraArgs = {'StorageClass': 'ONEZONE_IA'})
    except Exception as e:
        print("S3 sending error and retry...")
        s3.upload_file(zip_file ,bucket_name, 'home/'+zip_filename, ExtraArgs = {'StorageClass': 'ONEZONE_IA'})

    try:
        s3.head_object(Bucket=bucket_name, Key='home/'+zip_filename)
    except ClientError as e:
        return int(e.response['Error']['Code']) != 404
    else:
        return True


def warn_dataset_dir(limit_num, dir_entry):
    for (dir_path, sub_dirs, sub_files) in os.walk(dir_entry):
        if not os.path.isdir(dir_path):
            continue
        if os.path.islink(dir_path):
            continue
        if os.path.basename(dir_path)[0] == ".":
            continue

        img_paths = [sub_file for sub_file in sub_files
            if os.path.splitext(sub_file)[-1] == '.png'
            or os.path.splitext(sub_file)[-1] == '.jpg']

        len_img_paths = len(img_paths)
        if len_img_paths > int(limit_num):
            return print(dir_path + ': contains ' + str(len_img_paths) + ' images', file=sys.stderr)


def main(root_path, server_name, limit_num, dry_run):
    root_path = os.path.abspath(root_path)
    root_path_replaced = root_path.replace('/', '@')

    entries = os.listdir(root_path)
    files = [os.path.join(root_path, f) for f in entries
        if f[0] != "."
        and (os.path.islink(os.path.join(root_path, f))
             or os.path.isfile(os.path.join(root_path, f)))]
    dirs = [os.path.join(root_path, f) for f in entries
        if f[0] != "."
        and f not in ["anaconda3" , "dg_util" , "send_data" , "send_data_sample"]
        and not os.path.islink(os.path.join(root_path, f))
        and not os.path.isfile(os.path.join(root_path, f))]

    for dir_path in os.listdir(root_path):
        warn_dataset_dir(limit_num, dir_path)

    for dir_path in dirs:
        dir_name = os.path.basename(dir_path)
        tar_name = server_name + root_path_replaced + '@' + dir_name + '.tar.xz'
        tar_path = os.path.join(root_path, tar_name)
        inject_run(['tar', 'cJf', tar_path, '-C', os.path.dirname(dir_path), dir_name], dry_run)
        ret = True
        if dry_run:
            print('upload_s3:', tar_path)
        else:
            ret = upload_s3(tar_path, tar_name)
        if ret:
            inject_run(['rm', tar_path], dry_run)
            inject_run(['rm', '-rf', dir_path], dry_run)
            if not dry_run:
                print(tar_path)
        else:
            print('FAILED upload_s3: ', tar_path)

    if len(files) > 0:
        tar_name = server_name + root_path_replaced + '.tar.xz'
        tar_path = os.path.join(root_path, tar_name)
        inject_run(['tar', 'cJf', tar_path, '-C', root_path] + files, dry_run)
        ret = True
        if dry_run:
            print('upload_s3:', tar_path)
        else:
            ret = upload_s3(tar_path, tar_name)
        if ret:
            inject_run(['rm', tar_path], dry_run)
            inject_run(['rm'] + files, dry_run)
            if not dry_run:
                print(tar_path)
        else:
            print('FAILED upload_s3: ', tar_path)

    for dir_path in dirs:
        subprocess.run(['rm'] + files)

if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument('--dry_run', '--dry-run', action='store_true')
    parser.add_argument('--limit_num', '--limit-num', default=100)
    parser.add_argument('--path', default='/home/ubuntu')
    parser.add_argument('--server_name', '--server-name')
    args = parser.parse_args()
    main(args.path, args.server_name, args.limit_num, args.dry_run)
