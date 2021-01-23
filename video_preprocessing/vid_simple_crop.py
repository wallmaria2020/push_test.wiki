import os
import argparse
from glob import glob
import numpy as np
from PIL import Image, ImageFile
from tqdm import tqdm
import cv2
from dlib import get_frontal_face_detector, shape_predictor
from imutils import face_utils
import matplotlib.pyplot as plt


def calc_black_region_ratio(PIL_img):
    img_array = np.asarray(PIL_img)
    ratio = np.mean((img_array[:, :, 0] == 0) & (img_array[:, :, 1] == 0) & (img_array[:, :, 2] == 0))
    return ratio


def points2landmarks(points):
    # see the following page for definition of annotation points
    # https://ibug.doc.ic.ac.uk/resources/300-W/
    jaw = points[0:17]
    right_eyebrow = points[17:22]
    left_eyebrow = points[22:27]
    nose = points[27:36]
    right_eye = points[36:42]
    left_eye = points[42:48]
    mouth = points[48:60]
    lip = points[60:68]

    landmarks = {
        'jaw': jaw,
        'right_eyebrow': right_eyebrow,
        'left_eyebrow': left_eyebrow,
        'nose': nose,
        'right_eye': right_eye,
        'left_eye': left_eye,
        'mouth': mouth,
        'lip': lip
    }
    return landmarks


class FaceLandmarkDetector(object):
    def __init__(self, landmark_predictor_path=None):
        if landmark_predictor_path:
            self.landmark_predictor_path = landmark_predictor_path
        else:
            self.landmark_predictor_path = "shape_predictor_68_face_landmarks.dat"

        self.detector = get_frontal_face_detector()
        self.predictor = shape_predictor(self.landmark_predictor_path)

    def detect(self, img, return_type='landmarks'):
        """
        detect face landmarks of a given image

        Parameters
        ----------
        img: PIL.Image, RGB

        Returns
        -------
        landmarks : dict of np.array (None, 2)
            e.g. landmarks['jaw'][:, 0] are the x-coordinates of jaw
            landmarks, and landmars['jaw'][:, 1] are the y-coorinates.
        """
        landmarks = []
        points_list = []
        dets, score, _ = self.detector.run(img, 0)
        if len(dets) == 0:
            return None
        for rect in dets:
            points = self.predictor(img, rect)
            points = face_utils.shape_to_np(points)
            points_list.append(points)
            landmarks.append(points2landmarks(points))

        if return_type == 'points':
            return points_list, score
        return landmarks, score


class FaceCropper:
    def __init__(self, resolution, mirror_padding, check_resolution=False, upper_limit_of_black_region_ratio=0.05):
        self.resolution = resolution
        self.check_resolution = check_resolution
        self.mirror_padding = mirror_padding
        self.upper_limit_of_black_region_ratio = upper_limit_of_black_region_ratio
        self.face_landmark_detector = FaceLandmarkDetector()
        self.n_all = 0
        self.n_small = 0
        self.n_detected = 0
        self.n_not_detected = 0
        self.m_all_face = 0
        self.m_low_resolution = 0
        self.m_high_black_region_ratio = 0
        self.m_ok_face = 0

    def _crop_face_by_landmarks(self, input_img, landmark_points):
        input_img_array = np.asarray(input_img)
        left_eye = landmark_points[36:42].mean(axis=0)
        right_eye = landmark_points[42:48].mean(axis=0)
        mouth_left = landmark_points[48]
        mouth_right = landmark_points[54]

        center_eyes = (left_eye + right_eye) / 2 + 0.5
        mouth_center = (mouth_left + mouth_right) / 2 + 0.5
        left_eye_to_right_eye = right_eye - left_eye
        eye_to_mouth = mouth_center - center_eyes

        new_x = left_eye_to_right_eye - np.array([-eye_to_mouth[1], eye_to_mouth[0]])
        new_x /= np.linalg.norm(new_x)
        new_x *= max(np.linalg.norm(left_eye_to_right_eye) * 2.0, np.linalg.norm(eye_to_mouth) * 1.8)
        length = np.linalg.norm(new_x) * 1.2

        if self.check_resolution:
            if length * 2 <= self.resolution:
                return None

        # area expantion and translation to center
        move_xy = np.array((input_img.size[0] / 2, input_img.size[1] / 2))
        translated_img_size = (input_img.size[0] * 2, input_img.size[1] * 2)
        if self.mirror_padding == True:
            pad_w = input_img_array.shape[1]
            pad_h = input_img_array.shape[0]
            translated_img_array = np.pad(input_img_array, ((int(pad_h/2), int(pad_h/2)), (int(pad_w/2), int(pad_w/2)), (0, 0)), mode='reflect')
        else:
            translated_img_array = np.zeros((input_img.size[1] * 2, input_img.size[0] * 2, 3), dtype=np.uint8)
        index0 = (int(move_xy[1]), int(move_xy[1] + input_img.size[1]))
        index1 = (int(move_xy[0]), int(move_xy[0] + input_img.size[0]))
        translated_img_array[index0[0]:index0[1], index1[0]:index1[1]:] = input_img_array

        # rotate input_image on face_center
        face_center = center_eyes + eye_to_mouth * 0.1 + move_xy  # translate face_center
        # angle = 90 - np.degrees(np.arctan2(*new_x.tolist()))
        angle = 0
        rotation_matrix = cv2.getRotationMatrix2D(tuple(face_center.tolist()), angle, scale=1)
        rotated_translated_img_array = cv2.warpAffine(translated_img_array, rotation_matrix, translated_img_size,
                                     flags=cv2.INTER_LANCZOS4)
        rotated_translated_img = Image.fromarray(rotated_translated_img_array)

        # crop and resize facial image
        # cropped_points = [face_center[0] - length,
        #                   face_center[1] - length,
        #                   face_center[0] + length,
        #                   face_center[1] + length
        #                   ]
        cropped_points = [face_center[0], face_center[1], face_center[0], face_center[1]]
        # cropped_img = rotated_translated_img.crop(cropped_points)
        # return cropped_img
        return cropped_points, length, rotated_translated_img

    def crop_face_from_path(self, image_path):
        '''
        crop image from given image_path.
        Input
            image_path: input image path  (dtype=str)
        Output
            cropped_image: cropped image (dtype=PIL.image)
        '''
        input_img = Image.open(image_path).convert("RGB")
        return self.crop_face_from_image(input_img)

    def crop_face_from_image(self, input_img):
        '''
        crop image from given input_img.
        Input
            input_img: input image (dtype=PIL.image)
        Output
            cropped_image: cropped image (dtype=PIL.image)
        '''
        self.n_all += 1

        input_img_array = np.asarray(input_img)
        try:
            flattened_landmarks_list, score_list = self.face_landmark_detector.detect(input_img_array, return_type='points')
        except:
            return None

        if flattened_landmarks_list is None:
            # print(image_path)
            # print("landmarks are not detected")
            self.n_not_detected += 1
            return None
        self.n_detected += 1

        # cropped_imgs = []
        crop_coods = []
        length_l = []
        rotated_translated_imgs = []
        self.m_all_face += len(flattened_landmarks_list)
        for flattened_landmarks in flattened_landmarks_list:
            # cropped_img = self._crop_face_by_landmarks(input_img, flattened_landmarks)
            crop_cood, length, rotated_translated_img = self._crop_face_by_landmarks(input_img, flattened_landmarks)
            crop_coods.append(crop_cood)
            length_l.append(length)
            rotated_translated_imgs.append(rotated_translated_img)
            # if self.check_resolution:
            #     if cropped_img is None:
            #         self.m_low_resolution += 1
            #         print(image_path)
            #         print('low resolution')

            # if cropped_img is not None:
            #     black_region_ratio = calc_black_region_ratio(cropped_img)
            #     if black_region_ratio > self.upper_limit_of_black_region_ratio:
            #         self.m_high_black_region_ratio += 1
            #         cropped_img = None
            #     elif self.resolution == -1:
            #         pass
            #     else:
            #         self.m_ok_face += 1
            #         cropped_img = cropped_img.resize((self.resolution, self.resolution),
            #                                          resample=Image.LANCZOS)

            # cropped_imgs.append(cropped_img)
        # return cropped_imgs
        return [crop_coods, length_l, rotated_translated_imgs, score_list]

    def summary(self):
        print('Resolution: %d' % self.resolution)
        print('Upper limit of black region ratio %.0f%%' % (self.upper_limit_of_black_region_ratio * 100))
        print()
        print('All images: %d' % self.n_all)
        print('Small images: %d(%.2f%%)' % (self.n_small, self.n_small / self.n_all * 100))
        print('Detected images: %d(%.2f%%)' % (self.n_detected, self.n_detected / self.n_all * 100))
        print('Not detected images: %d(%.2f%%)' % (self.n_not_detected, self.n_not_detected / self.n_all * 100))
        print()
        print('All faces: %d(%.2f%% for Detected images) ' % (self.m_all_face, self.m_all_face / self.n_detected * 100))
        print('OK faces: %d(%.2f%%)' % (self.m_ok_face, self.m_ok_face / self.m_all_face * 100))
        print('Low resolution faces: %d(%.2f%%)' % (self.m_low_resolution, self.m_low_resolution / self.m_all_face * 100))
        print('High black region ratio faces: %d(%.2f%%)' % (self.m_high_black_region_ratio, self.m_high_black_region_ratio / self.m_all_face * 100))
        print()
        print('OK faces / All images: %.2f%% ' % (self.m_ok_face / self.n_all * 100))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input_dir', type=str)
    parser.add_argument('output_dir', type=str)
    parser.add_argument('resolution', type=int, help='crop resolution. If you set resolution = -1, you can skip resizing process.')
    parser.add_argument('--mirror_padding', action='store_true', default=False, help='If you add this option, mirror padding is excecuted.')
    parser.add_argument('--track', action='store_true', help='If you add this option, you get tracking face_center video.')
    parser.add_argument('--detect_score', action='store_true', help='If you add this option, you get face detecting score graph.')
    args = parser.parse_args()

    # image_names = [f for f in os.listdir(args.input_dir) if f.endswith(('.png', '.jpg'))]
    vid_paths = sorted(glob(os.path.join(args.input_dir, '*.mp4')))
    os.makedirs(args.output_dir, exist_ok=True)
    face_cropper = FaceCropper(args.resolution, check_resolution=False, mirror_padding=args.mirror_padding, upper_limit_of_black_region_ratio=1.)

    for vid_path in vid_paths:
        vid_name = os.path.basename(vid_path)
        tqdm.write(vid_name)
        cap = cv2.VideoCapture(vid_path)
        total_frame = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        pbar = tqdm(total=total_frame)
        #  全フレームからcropの座標を収集し，平均を算出
        i = 0
        crop_coods = []
        length_l = []
        rotated_translated_imgs = []
        scores = []
        while(1):
            ret, frame = cap.read()
            if not ret or frame is None or i > total_frame:
                break
            # if i > 90:
            #     break
            crop_data = face_cropper.crop_face_from_image(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
            if crop_data is None:
                continue
            crop_cood = crop_data[0]
            length = crop_data[1]
            rotated_translated_img = crop_data[2]
            score = crop_data[3]
            crop_coods.append(crop_cood[0])
            length_l.append(length[0])
            rotated_translated_imgs.append(rotated_translated_img[0])
            scores.append(score[0])
            pbar.update()
            i += 1
        pbar.close()
        print('crop done')
        if args.detect_score:
            plt.plot(np.arange(len(scores)), scores, label='detect socre')
            plt.savefig(os.path.join(args.output_dir, os.path.splitext(vid_name)[0] + '.png'))
            plt.clf()
        ####
        # 全フレームの平均のbboxのサイズを使って動画をcrop
        print('start post-process')
        fmt = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
        fps = cap.get(cv2.CAP_PROP_FPS)
        size = (args.resolution, args.resolution)
        cropped_vid = cv2.VideoWriter(os.path.join(args.output_dir, vid_name), fmt, fps, size)

        crop_coods = np.array(crop_coods)
        length_l = np.array(length_l)
        mean_length = np.mean(length_l)
        mean_crop_cood = np.mean(crop_coods, axis=0)
        for crop_cood, rotated_translated_img in zip(crop_coods, rotated_translated_imgs):
            if not args.track:
                crop_cood = mean_crop_cood
            crop_cood_ = [
                crop_cood[0] - mean_length,
                crop_cood[1] - mean_length,
                crop_cood[0] + mean_length,
                crop_cood[1] + mean_length
            ]
            cropped_img = rotated_translated_img.crop(crop_cood_)
            cropped_img = cropped_img.resize((args.resolution, args.resolution), resample=Image.LANCZOS)
            cropped_img_ = np.array(cropped_img, dtype=np.uint8)
            cropped_img_ = cv2.cvtColor(cropped_img_, cv2.COLOR_RGB2BGR)
            cropped_vid.write(cropped_img_)
        cap.release()
        cropped_vid.release()
        break

if __name__ == '__main__':
    main()
