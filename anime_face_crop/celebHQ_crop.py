import numpy as np
from PIL import Image, ImageFile
import cv2
from animeface import detect


def get_rect_center(rect):
    return np.array([rect.x + rect.width // 2,
                     rect.y + rect.height // 2])

def get_face_parts_info(body_img):
    all_faces_info = detect(body_img)
    if len(all_faces_info) == 0:
        return None
    else:
        faces_likelihood = np.array([info.likelihood for info in all_faces_info])
        max_ll_face_idx = np.argmax(faces_likelihood)
        face_info = all_faces_info[max_ll_face_idx]

        left_eye_rect = face_info.left_eye.pos
        right_eye_rect = face_info.right_eye.pos
        mouth_rect = face_info.mouth.pos

        left_eye_center = get_rect_center(left_eye_rect)
        right_eye_center = get_rect_center(right_eye_rect)
        mouth_center = get_rect_center(mouth_rect)
        return left_eye_center, right_eye_center, mouth_center


def get_2x_expanded_image(img, mirror_padding):
    w, h = img.size
    img_arr = np.array(img)
    if mirror_padding:
        exp_img_arr = np.pad(img_arr,
                             ((h // 2, h // 2), (w // 2, w // 2), (0, 0)),
                             mode='reflect')
    else:
        exp_img_arr = np.pad(img_arr,
                             ((h // 2, h // 2), (w // 2, w // 2), (0, 0)),
                             mode='constant',
                             constant_values=0)
    exp_img = Image.fromarray(exp_img_arr)
    return exp_img

def get_rotated_image(img, center, angle):
    img_arr = np.array(img)
    rot_mat = cv2.getRotationMatrix2D(tuple(center.tolist()), angle, scale=1)
    rot_img_arr = cv2.warpAffine(img_arr, rot_mat, img.size,
                                 flags=cv2.INTER_LANCZOS4)
    rot_img = Image.fromarray(rot_img_arr)
    return rot_img

def get_orthogonal_vector_2D(v):
    return np.array([-v[1], v[0]])

def get_square_vertices(center, length):
    x, y = center
    l_half = length
    sq_vs = [x - l_half, y - l_half, x + l_half, y + l_half]
    return sq_vs


def get_new_face_direction_vector(eyes_displ, eye_mouth_displ):
    v = eyes_displ - get_orthogonal_vector_2D(eye_mouth_displ)
    if v[0] < 0.:
        v = -1. * v
    return v

def get_face_rotate_angle(eyes_displ, eye_mouth_displ):
    new_face_dir = get_new_face_direction_vector(eyes_displ, eye_mouth_displ)
    angle = np.degrees(np.arctan2(new_face_dir[1], new_face_dir[0]))
    return angle

def get_face_length(eyes_displ, eye_mouth_displ):
    return int(max(2.0 * np.linalg.norm(eyes_displ),
                   1.8 * np.linalg.norm(eye_mouth_displ)))


def get_cropped_face_image(body_img,
                           rez=-1,
                           mirror_padding=False):
    # Detecting parts on the face
    face_info = get_face_parts_info(body_img)
    if face_info is None:
        print('No face was detected.')
        return None
    left_eye_center, right_eye_center, mouth_center = face_info

    # Calculating parameters needed for CelebHQ-crop
    eyes_center = (left_eye_center + right_eye_center) // 2
    eyes_displ = right_eye_center - left_eye_center
    eye_mouth_displ = mouth_center - eyes_center
    face_center = (eyes_center + 0.1 * eye_mouth_displ).astype(np.int64)
    rotate_angle = get_face_rotate_angle(eyes_displ, eye_mouth_displ)
    face_length = get_face_length(eyes_displ, eye_mouth_displ)

    # Expanding the body with padding (for rotation)
    exp_body_img = get_2x_expanded_image(body_img, mirror_padding)
    transl_displ = np.array(body_img.size) // 2
    exp_face_center = face_center + transl_displ

    # Rotating the body on the center of its face
    rotated_exp_body_img = get_rotated_image(exp_body_img, exp_face_center, rotate_angle)

    # Cropping the face from the body
    face_square_vertices = get_square_vertices(exp_face_center, face_length)
    cropped_face_img = rotated_exp_body_img.crop(face_square_vertices)

    # Resuzing the cropped face
    if rez > 0:
        cropped_face_img = cropped_face_img.resize((rez, rez),
                                                   resample=Image.LANCZOS)
    return cropped_face_img


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('body_path')
    parser.add_argument('face_path')
    parser.add_argument('--rez', type=int, default=-1)
    parser.add_argument('--mirror_padding', action='store_true')
    args = parser.parse_args()

    body_img = Image.open(args.body_path).convert('RGB')
    face_img = get_cropped_face_image(body_img,
                                      rez=args.rez,
                                      mirror_padding=args.mirror_padding)
    if face_img is not None:
        face_img.save(args.face_path)
