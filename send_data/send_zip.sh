#!/bin/sh
sudo apt-get install awscli
sudo apt-get install python-boto
python search_images_folder.py 100
python send_data_server.py --server_name $1 --ip_adress $2
python send_s3.py --server_name $1