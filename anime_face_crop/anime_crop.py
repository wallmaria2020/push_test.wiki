import numpy as np
from PIL import Image, ImageFile
import cv2
from animeface import detect


def get_box_from_pos(pos):
    '''
    format : (x0, y0, x1, y1)
    '''
    return (pos.x, pos.y,
            pos.x + pos.width, pos.y + pos.height)

def get_box_center(box):
    '''
    format : (x, y)
    '''
    return np.array(((box[0] + box[2]) // 2,
                     (box[1] + box[3]) // 2))

def get_2x_expanded_image(img):
    w, h = img.size
    img_arr = np.array(img)
    exp_img_arr = np.pad(img_arr,
                         ((h // 2, h // 2), (w // 2, w // 2), (0, 0)),
                         mode='constant',
                         constant_values=255)
    exp_img = Image.fromarray(exp_img_arr)
    return exp_img

def get_angle_from_vector(v):
    angle = np.degrees(np.arctan2(v[1], v[0]))
    return angle

def get_rotated_image(img, rot_mat):
    img_arr = np.array(img)
    rot_img_arr = cv2.warpAffine(img_arr, rot_mat, img.size,
                                 flags=cv2.INTER_LANCZOS4,
                                 borderValue=(255,255,255))
    rot_img = Image.fromarray(rot_img_arr)
    return rot_img


def get_face_parts_info(body_img):
    all_faces_info = detect(body_img)
    if len(all_faces_info) == 0:
        return None
    else:
        faces_likelihood = np.array([info.likelihood for info in all_faces_info])
        max_ll_face_idx = np.argmax(faces_likelihood)
        face_info = all_faces_info[max_ll_face_idx]

        face_box = get_box_from_pos(face_info.face.pos)
        l_eye_box = get_box_from_pos(face_info.left_eye.pos)
        r_eye_box = get_box_from_pos(face_info.right_eye.pos)

        return face_box, r_eye_box, l_eye_box

def get_holizontalized_eye_centers(r_eye_center, v_btw_eyes, face_center, rot_mat):
    rot_r_eye_center = (face_center + np.dot(rot_mat, r_eye_center - face_center)).astype(np.int64)
    len_btw_eyes = np.linalg.norm(v_btw_eyes)
    rot_l_eye_center = (rot_r_eye_center + np.array([len_btw_eyes, 0])).astype(np.int64)
    return rot_r_eye_center, rot_l_eye_center

def get_crop_face_box(r_eye_center, l_eye_center,
                      horiz_ratio_2_eyes, eyes_vrt_ratio):
    len_btw_eyes = l_eye_center[0] - r_eye_center[0]
    rez = int(horiz_ratio_2_eyes * len_btw_eyes)
    displ_lu_bound_2_l_eye = np.array(((horiz_ratio_2_eyes-1) / 2 * len_btw_eyes,
                                       eyes_vrt_ratio * rez), dtype=np.int64)
    lu_bound = r_eye_center - displ_lu_bound_2_l_eye
    crop_face_box = (lu_bound[0],
                     lu_bound[1],
                     lu_bound[0] + rez,
                     lu_bound[1] + rez)
    return crop_face_box

def get_cropped_face_image(body_img,
                           rez=-1,
                           white_margin_ratio=0.2,
                           horiz_ratio_2_eyes=3.6,
                           eyes_vrt_ratio=0.5):
    # Detecting parts on the face
    face_info = get_face_parts_info(body_img)
    if face_info is None:
        print('No face was detected.')
        return None
    face_box, r_eye_box, l_eye_box = face_info

    # Calculating parameters for cropping
    w_face = face_box[2] - face_box[0]
    h_face = face_box[3] - face_box[1]
    orig_face_center = get_box_center(face_box)
    orig_l_eye_center = get_box_center(l_eye_box)
    orig_r_eye_center = get_box_center(r_eye_box)
    v_btw_eyes = orig_l_eye_center - orig_r_eye_center
    angle = get_angle_from_vector(v_btw_eyes)

    # Cropping the face (with the margin)
    w_body, h_body = body_img.size
    exp_rate = 1. + white_margin_ratio
    face_center = np.array((exp_rate * w_face,
                            exp_rate * h_face), dtype=np.int64)
    expd_body_img = get_2x_expanded_image(body_img)
    exp_face_box = (w_body//2 + orig_face_center[0] - face_center[0],
                    h_body//2 + orig_face_center[1] - face_center[1],
                    w_body//2 + orig_face_center[0] + face_center[0],
                    h_body//2 + orig_face_center[1] + face_center[1])
    face_img = expd_body_img.crop(exp_face_box)

    # Rotating the cropped face (and the vector between eyes)
    l_eye_center = orig_l_eye_center - (orig_face_center - face_center)
    r_eye_center = orig_r_eye_center - (orig_face_center - face_center)
    rot_mat = cv2.getRotationMatrix2D(tuple(face_center.tolist()), angle, scale=1)
    rot_face_img = get_rotated_image(face_img, rot_mat)

    # Cropping the rotated face
    rot_mat_2D = rot_mat[:, :2]
    rot_r_eye_center, rot_l_eye_center = get_holizontalized_eye_centers(r_eye_center,
                                                                        v_btw_eyes,
                                                                        face_center,
                                                                        rot_mat_2D)
    crop_face_box = get_crop_face_box(rot_r_eye_center, rot_l_eye_center,
                                      horiz_ratio_2_eyes, eyes_vrt_ratio)
    cropped_face_img = rot_face_img.crop(crop_face_box)

    # Resizing the cropped face (if needed)
    if rez >= 0:
        cropped_face_img = cropped_face_img.resize((rez, rez),
                                                   resample=Image.LANCZOS)
    return cropped_face_img


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('body_path')
    parser.add_argument('face_path')
    parser.add_argument('--rez', type=int, default=-1)
    args = parser.parse_args()

    body_img = Image.open(args.body_path).convert('RGB')
    face_img = get_cropped_face_image(body_img,
                                      rez=args.rez)
    if face_img is not None:
        face_img.save(args.face_path)
