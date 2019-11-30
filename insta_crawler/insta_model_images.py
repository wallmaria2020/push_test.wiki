# -*- coding: utf-8 -*-
import instaloader
import csv
from tqdm import tqdm
import slackweb
import sys

url = 'https://hooks.slack.com/services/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'
slack = slackweb.Slack(url=url)

args = sys.argv
user_lists = args[1]

# csv_file=open('insta_list.txt')
csv_file = open(user_lists)
f=csv.reader(csv_file,delimiter=",")

model_ids=[]
model_names=[]
for row in f:
    insta_id=row[2]
    name=row[0]
    model_ids.append(insta_id)
    model_names.append(name)

L = instaloader.Instaloader(download_comments=False,download_videos=False,save_metadata=False,download_video_thumbnails=False, download_geotags=False)

for i,model_id in tqdm(enumerate(model_ids)):
    if i>43:
        try:
            text=model_names[i]+'のinstagramの画像のダウンロードを開始します('+str(i+1)+'/'+str(len(model_ids))+')。'
            slack.notify(text=text)
            profile = instaloader.Profile.from_username(L.context, model_id)
            L.download_profiles([profile])
        except:
            pass
        
