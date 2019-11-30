# -*- coding: utf-8 -*-
import instaloader
import csv
from tqdm import tqdm
import slackweb
import sys
import re

url = 'https://hooks.slack.com/services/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'
slack = slackweb.Slack(url=url)

args = sys.argv
user_lists = args[1]
output_dir = args[2]

# csv_file=open('insta_list.txt')
# csv_file = open(user_lists)
# f=csv.reader(csv_file,delimiter=",")

user_ids=[]
f = open(user_lists)
for row in f:
    if row is not None:
        user_ids.append(re.sub("\n", "", row))

# print(user_names)
L = instaloader.Instaloader(dirname_pattern = output_dir, download_comments=False,download_videos=False,save_metadata=False,download_video_thumbnails=False, download_geotags=False)

for i,user_id in tqdm(enumerate(user_ids)):
    try:
        text=user_id+'のinstagramの画像のダウンロードを開始します('+str(i+1)+'/'+str(len(user_ids))+')。'
        slack.notify(text=text)
        profile = instaloader.Profile.from_username(L.context, user_id)
        L.download_profiles([profile])
    except:
        pass
    
