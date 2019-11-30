# -*- coding: utf-8 -*-
import instaloader
import csv
from tqdm import tqdm
import slackweb
import os
import re
import sys
import shutil

# url = 'https://hooks.slack.com/services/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'
# slack = slackweb.Slack(url=url)
args = sys.argv

account_name = args[1]
path_w = account_name + "@user_list.txt"

L = instaloader.Instaloader(download_pictures = False ,download_comments=False,download_videos=False,save_metadata=False,download_video_thumbnails=False, download_geotags=False)
L.download_profile(account_name, profile_pic=False, profile_pic_only=False, fast_update=False, download_stories=False, download_stories_only=False, download_tagged=False, download_tagged_only=False, post_filter=None, storyitem_filter=None)


#以下、@user_idを抽出する
pattern = '@.*?([a-zA-Z0-9_]+)[\s]'
pattern_ = '@.*?([a-zA-Z0-9_.]+)'
name_list = []

text_list = os.listdir(account_name)
for text_name in text_list:
    if os.path.splitext(text_name)[1] == ".txt":
        with open(os.path.join(account_name, text_name)) as f:
            texts = f.readlines()
        # print(texts)
        tmp = [re.search(pattern_, te).group()[1:] for te in texts if re.search(pattern, re.sub("@"+account_name, "\n",te)) is not None]
        # print(tmp)
        name_list.extend(tmp)

with open(path_w, "w") as f:
    f.write('\n'.join(name_list))

shutil.rmtree(account_name)





