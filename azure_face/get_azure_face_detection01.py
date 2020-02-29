import json
import os
import cv2
import argparse
import requests
from time import sleep


def face_api(matrix_images_path, matrix_images, max_ress, output_dir):
    # set to your own subscription key value
    subscription_key = "<your subsctiption key>"
    face_api_url = '<your face api url>/face/v1.0/detect'
    for i, matrix_image in enumerate(matrix_images):
        image_file_path = matrix_image

        headers = {'Content-Type': 'application/octet-stream',
                   'Ocp-Apim-Subscription-Key': subscription_key}

        params = {
            'returnFaceId': 'true',
            'returnFaceLandmarks': 'false',
            'returnFaceRectangles': 'true',
            'returnFaceAttributes': 'age,gender,headPose,smile,facialHair,glasses,emotion,hair,makeup,'
                                    'occlusion,accessories,blur,exposure,noise',
        }

        data = open(image_file_path, 'rb').read()

        response = requests.post(face_api_url, params=params,
                                 headers=headers, data=data)
        faces = response.json()

        for face in faces:
            top = int(face['faceRectangle']['top']/max_ress[i])  # 上から何番目の顔であるのか(0~9)
            left = int(face['faceRectangle']['left']/max_ress[i])  # 左から何晩目の顔であるのか(0~9)
            # print(matrix_images_path[i][top][left])  # 現在読み取っている顔の元ファイル名
            with open(output_dir + os.sep +
                      os.path.splitext(os.path.basename(matrix_images_path[i][top][left]))[0] +
                      '.json', 'w') as output:
                # もしfaceRectangleが必要ならここでface['faceRectangle']['top']-=top*maz_ress[i], face['faceRectangle']['left']-=left*maz_ress[i]などにして出力してください
                json.dump(face, output)
        os.remove(image_file_path)
        sleep(3)


def concat_100images(images_dir, output_dir, resolution):
    matrix_images = []
    max_ress = []
    files = os.listdir(images_dir)
    images_path = []
    for file in files:
        file_name, extension = os.path.splitext(file)
        if extension in ['.jpeg', '.jpg', '.png', '.JPG']:
            images_path.append(file_name + extension)
    images_path.sort()
    images100_path_list = [images_path[i:i + 100] for i in range(0, len(images_path), 100)]

    matrix_images_path = []

    for images100_path in images100_path_list:
        res = []
        im_list_ = []
        for image_path in images100_path:
            im = cv2.imread(images_dir + image_path)
            im_list_.append(im)
            res.append(im.shape[0])

        resize_size = max([max(res), resolution])
        for i, im_ in enumerate(im_list_):
            im_list_[i] = cv2.resize(im_, (resize_size, resize_size))
        im_matrix = [im_list_[i:i + 10] for i in range(0, len(im_list_), 10)]

        matrix_image = cv2.vconcat([cv2.hconcat(im_list_h) for im_list_h in im_matrix])
        matrix_images.append(matrix_image)
        max_ress.append(resize_size)

        matrix_images_path.append([images100_path[i:i + 10] for i in range(0, len(images100_path), 10)])

    temp_matrix_image_path = []
    for i, matrix_image in enumerate(matrix_images):
        temp_file_name = output_dir + os.sep + 'tempMatrix_' + str(i)+'.png'
        cv2.imwrite(temp_file_name, matrix_image)
        temp_matrix_image_path.append(temp_file_name)

    return matrix_images_path, temp_matrix_image_path, max_ress


if __name__ == '__main__':
    # parser
    parser = argparse.ArgumentParser(description='')
    parser.add_argument('--input_dir', type=str, default='./hoge', help='input images dir (png or jpg or jpeg or JPG)')
    parser.add_argument('--output_dir', type=str, default='./hoge', help='output dir (json)')
    parser.add_argument('--resolution', type=int, default='./hoge', help='resized resolution (each image)')
    args = parser.parse_args()

    if not os.path.isdir(args.output_dir):
        os.makedirs(args.output_dir)

    matrix_images_path, matrix_images, max_ress = concat_100images(args.input_dir, args.output_dir, args.resolution)
    face_api(matrix_images_path, matrix_images, max_ress, args.output_dir)
