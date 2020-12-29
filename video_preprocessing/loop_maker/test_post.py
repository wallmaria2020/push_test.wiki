import os
import argparse
import requests
# from PIL import Image
# import json
# import base64
# from io import BytesIO
# import time
# import  numpy as np


# def conv_img_base642io(img_base64):
#     decoded = base64.b64decode(img_base64)
#     img_io = BytesIO(decoded)
#     return img_io


# def conv_img_base642pil(img_base64):
#     img_io = conv_img_base642io(img_base64)
#     img_pil = Image.open(img_io).convert('RGB')
#     return img_pil


# def load_img(path):
#     with open(path, 'rb') as f:
#         img_base64 = base64.b64encode(f.read())
#         if isinstance(img_base64, bytes):
#             img_base64 = str(img_base64, encoding='utf-8')
#     return img_base64 


# post mp4
def post_file(target_video, save_path, url):

    post_file_url = url
    headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/80.0.3987.87 Safari/537.36'
               ,'Accept-Language': 'en-US,en;q=0.9','Accept-Encoding':'gzip, deflate, br', 'token': 'token'}
    files = {"loopVideo": open(target_video, 'rb'), "Content-Type": "application/octet-stream"}
    post_response = requests.post(url=post_file_url, headers=headers, files=files, verify=False)
    post_response.raise_for_status()
    with open(save_path, 'wb') as f:
        f.write(post_response.content)
    print('post_response:{}'.format(post_response))


target_video = '/home/developer/5.mp4'
save_path = 'loop_result.mp4'
url = 'http://0.0.0.0:80/'
post_file(target_video, save_path, url)
