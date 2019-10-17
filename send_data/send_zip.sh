#!/bin/sh
apt-get install awscli
apt-get install boto3
python search_images_folder.py 100
python send_data_server.py --server_name $1
python send_s3.py --server_name $1