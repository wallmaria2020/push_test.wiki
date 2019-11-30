import instaloader
import slackweb
import sys
import os

args = sys.argv
hashtag = args[1]
output_dir = args[2]

url = 'https://hooks.slack.com/services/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'
slack = slackweb.Slack(url=url)

loader = instaloader.Instaloader(download_comments=False,download_videos=False,save_metadata=False,download_video_thumbnails=False, download_geotags=False)
loader.download_hashtag(hashtag, max_count=10**6)
slack.notify(text=f'hashtag #{hashtag} download done!')

os.rename("#"+hashtag, output_dir)

