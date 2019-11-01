#!/bin/bash
set -eu
region_name=$1
instance_name=$2
debug_mode=$3
server_name=${region_name}@${instance_name}
slack_url=https://hooks.slack.com/services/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

sudo apt-get install -y awscli python3-boto3
aws configure set aws_access_key_id AKIASOBPM4L4WRVDV22J
aws configure set aws_secret_access_key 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
aws configure set default.region ${region_name}

if [ ${debug_mode} = 1 ]; then
    notify_str='This is debug mode.'
else
    notify_str=''
fi

curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name} is starting. ${notify_str}\"}" ${slack_url}
SECONDS=0

curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name}: search_images_folder.py. ${notify_str}\"}" ${slack_url}
echo "search_images_folder.py: start"
if [ ${debug_mode} = 0 ]; then
    python3 search_images_folder.py --limit_num 100
fi
echo "search_images_folder.py: done"
if [ -s send_data_list.txt ]; then
    if [ $# = 4 ]; then
        data_server=$4
    else
        data_server=35.160.253.189
    fi
    set +e
    ssh -q -o CheckHostIP=no -o LogLevel=ERROR -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null ubuntu@${data_server} exit
    if [ $? -ne 0 ]; then
        echo "Some error happened to accessing ubuntu@${data_server}"
        curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name} is failed.\nssh error\"}" ${slack_url}
        exit 1
    fi
    set -e
    curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name}: send_data_server.py. ${notify_str}\"}" ${slack_url}
    echo "send_data_server.py: start"
    if [ ${debug_mode} = 0 ]; then
        python3 send_data_server.py --server_name ${server_name} --ip_adress ${data_server}
    fi
    echo "send_data_server.py: done"
    echo "send_s3.py: start"
    if [ ${debug_mode} = 0 ]; then
        python3 send_s3.py --server_name ${server_name}
    fi
    echo "send_s3.py: done"
fi

curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name}: home.py. ${notify_str}\"}" ${slack_url}
echo "home.py: start"
if [ ${debug_mode} = 0 ]; then
    python3 home.py --server_name ${server_name}
fi
echo "home.py: done"

echo "conda.sh: start"
bash ./conda.sh ${instance_name} ${slack_url}
echo "conda.sh: done"

duration=$SECONDS
curl -X POST --data-urlencode "payload={\"text\":\"S3 backup of ${server_name} is done.\nelapsed: ${duration} seconds.\"}" ${slack_url}
