#!/bin/sh
sudo apt-get install awscli
aws configure set aws_access_key_id AKIASOBPM4L4WRVDV22J
aws configure set aws_secret_access_key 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
aws configure set default.region us-west-2

sudo apt-get install python-boto
python search_images_folder.py 100
if [ $# = 2 ]; then
    python send_data_server.py --server_name $1 --ip_adress $2
else
    python send_data_server.py --server_name $1 --ip_adress 35.160.253.189
python send_s3.py --server_name $1

python home.py --server_name $1

bash ./conda.sh $1

curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${1} is done.\"}" https://hooks.slack.com/services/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
