#!/bin/sh
sudo apt-get install awscli

sudo apt-get install python-boto
python search_images_folder.py 100
if [ $# = 2 ]; then
    python send_data_server.py --server_name $1 --ip_adress $2
else
    python send_data_server.py --server_name $1 --ip_adress 35.160.253.189
python send_s3.py --server_name $1

python home.py --server_name $1
