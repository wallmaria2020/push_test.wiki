#!/bin/sh
set -eu

region_name=$1
instance_name=$2
server_name=${region_name}@${instance_name}

sudo apt-get install -y awscli python3-boto3
aws configure set aws_access_key_id AKIASOBPM4L4WRVDV22J
aws configure set aws_secret_access_key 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
aws configure set default.region ${region_name}

python3 search_images_folder.py --limit_num 100
if [ -s send_data_list.txt ]; then
    if [ $# = 3 ]; then
        python3 send_data_server.py --server_name ${server_name} --ip_adress $3
    else
        python3 send_data_server.py --server_name ${server_name} --ip_adress 35.160.253.189
    fi
    python3 send_s3.py --server_name ${server_name}
fi

python3 home.py --server_name ${server_name}

bash ./conda.sh ${server_name}

curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name} is done.\"}" https://hooks.slack.com/services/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
