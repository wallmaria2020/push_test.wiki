#!/bin/sh

region_name=$1
instance_name=$2
server_name=${region_name}@${instance_name}

sudo apt-get install awscli
aws configure set aws_access_key_id AKIASOBPM4L4WRVDV22J
aws configure set aws_secret_access_key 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
aws configure set default.region ${region_name}

sudo apt-get install python-boto
python search_images_folder.py 100
if [ $# = 3 ]; then
    python send_data_server.py --server_name ${server_name} --ip_adress $3
else
    python send_data_server.py --server_name ${server_name} --ip_adress 35.160.253.189
python send_s3.py --server_name ${server_name}

python home.py --server_name ${server_name}

bash ./conda.sh ${server_name}

curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name} is done.\"}" https://hooks.slack.com/services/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
