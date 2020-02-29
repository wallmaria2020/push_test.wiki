# Azure face detection tool

##  concat 100 images and using face api
Please rewrite subscription_key and face_api_url (in line 11 and 12).   
Json data has 'faceId', 'faceRectangle' and 'faceAttribute'. (but 'faceRectangle' is based on grid image (10*10 concat image). If you wont to use 'faceRectangle', please rewrite line 40)

### requiements
- json
- os
- cv2
- argparse
- requests
- time

### usage

`python get_azure_face_detection01.py --input_dir * --output_dir * --resolution *`  

example :   
 `python get_azure_face_detection01.py --input_dir ./CelebHQ_128_250/ --output_dir ./output/ --resolution 150`

