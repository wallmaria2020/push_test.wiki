import cv2
import numpy as np
import os
from tqdm import tqdm
import scipy.stats
# import argparse
from options import benchmark
from options import get_args
from interpolate_loop_vid import interpolate_loop


@benchmark
def loop_maker(_args):
    args = _args

    # ===============================================================
    # setting
    filename = args.input_video

    # mes = "_AbsMean_centerRGBdist"
    side_frames = args.side_frames
    window_size = 9
    stride_size = 3
    max_size = 512
    length_sec = args.output_length_sec
    os.makedirs(args.output_dir, exist_ok=True)

    print("settings")
    print("\tside_frames :", side_frames)
    print("\twindow_size :", window_size)
    print("\tstride_size :", stride_size)
    print("\tmax_size :", max_size)

    # ===============================================================
    # read video
    basename = os.path.basename(filename)
    base, ext = os.path.splitext(basename)
    ext = ".mp4"

    if not args.interpolate:
        video = cv2.VideoCapture(filename)

        width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))
        read_frame_count = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_rate = int(video.get(cv2.CAP_PROP_FPS))

        frame_count = read_frame_count - 1
        p = video.set(cv2.CAP_PROP_POS_FRAMES, frame_count)
        ret, frame = video.read()
        while(not ret):
            frame_count -= 1
            p = video.set(cv2.CAP_PROP_POS_FRAMES, frame_count)
            ret, frame = video.read()
        frame_count += 1

        print("video status")
        print("\tsize :", (width, height))
        print("\tframe_count : %d (%d)" % (frame_count, read_frame_count))
        print("\tframe_rate :", frame_rate)

        # ===============================================================
        # make writer
        frame_rate = frame_rate     # フレームレート

        ratio = max_size / np.max([width, height])
        size = (width, height)
        resize = (int(width * ratio), int(height * ratio))  # 動画の画面サイズ

        print("\tresize :", resize)

        fmt = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')    # ファイル形式(ここではmp4)

        # ===============================================================
        # check frame space
        front_frames_space = (0, np.min([frame_count, side_frames]))
        back_frames_space = (np.max([0, frame_count - side_frames]), frame_count)

        print("frame spaces")
        print("\tfront_frames_space :", front_frames_space)
        print("\tback_frames_space :", back_frames_space)

        # ===============================================================
        # calculate dense optical flow
        front_flows = []
        front_frames = []
        back_flows = []
        back_frames = []

        p = video.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, frame = video.read()
        frame = cv2.resize(frame, resize)
        prvs = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv = np.zeros_like(frame)
        hsv[..., 1] = 255

        print("calc dense optical flow")

        print("front flows")
        prvs = None
        front_flow_writer = cv2.VideoWriter(
            os.path.join(args.output_dir, base + "_FrontOpticalFlow" + ext),
            fmt, frame_rate, resize
        )
        for i in tqdm(range(front_frames_space[0], front_frames_space[1], 1)):
            p = video.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = video.read()

            frame = cv2.resize(frame, resize)

            next = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # if type(prvs) is not type(None):
            if prvs is not None:
                flow = cv2.calcOpticalFlowFarneback(prvs, next, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                front_flows.append(flow)
                front_frames.append(scipy.stats.zscore(frame, axis=None))

                mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                hsv[..., 0] = ang * 180 / np.pi / 2
                hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)
                rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

                front_flow_writer.write(rgb)

            prvs = next
        front_flows = np.array(front_flows)
        front_flow_writer.release()

        print("back flows")
        prvs = None
        back_flow_writer = cv2.VideoWriter(
            os.path.join(args.output_dir, base + "_BackOpticalFlow" + ext),
            fmt, frame_rate, resize
        )
        for i in tqdm(range(back_frames_space[0], back_frames_space[1], 1)):
            p = video.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = video.read()

            frame = cv2.resize(frame, resize)

            next = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # if type(prvs) is not type(None):
            if prvs is not None:
                flow = cv2.calcOpticalFlowFarneback(prvs, next, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                back_flows.append(flow)
                back_frames.append(scipy.stats.zscore(frame, axis=None))

                mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                hsv[..., 0] = ang * 180 / np.pi / 2
                hsv[..., 2] = cv2.normalize(mag, None, 0, 255, cv2.NORM_MINMAX)
                rgb = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

                back_flow_writer.write(rgb)

            prvs = next
        back_flows = np.array(back_flows)
        back_flow_writer.release()

        # ===============================================================
        # find loop block
        min_dist = None
        loop_pos = (-1, -1)

        print("finding loop block")
        for f_idx in tqdm(range(0, len(front_flows) - window_size, stride_size)):
            front_sequence = front_flows[f_idx:f_idx + window_size]
            front_sequence = scipy.stats.zscore(front_sequence, axis=None)

            front_center_frame = scipy.stats.zscore(front_frames[f_idx + window_size // 2], axis=None)

            for b_idx in tqdm(range(0, len(back_flows) - window_size, stride_size)):
                back_sequence = back_flows[b_idx:b_idx + window_size]
                back_sequence = scipy.stats.zscore(back_sequence, axis=None)

                back_center_frame = scipy.stats.zscore(back_frames[b_idx + window_size // 2], axis=None)

                window_dist = np.mean(np.abs(back_sequence - front_sequence))
                centerRGBdist = np.mean(np.abs(front_center_frame - back_center_frame))
                # print(window_dist, centerRGBdist)
                dist = window_dist + centerRGBdist

                if min_dist is None:
                    min_dist = dist
                    loop_pos = (f_idx, b_idx)
                elif min_dist > dist:
                    min_dist = dist
                    loop_pos = (f_idx, b_idx)
        print()
        print("loop block :", [loop_pos[0], loop_pos[1] + (frame_count - side_frames)], "-", min_dist)

        # ===============================================================
        # find loop block
        print("clip loop block")
        # loop_vid_path = os.path.join(args.output_dir, base + "_LoopBlock%s_%d_%d_%d" % (mes, side_frames, window_size, stride_size) + ext)
        loop_vid_path = os.path.join(args.output_dir, base + '_loop{}'.format(ext))
        loop_writer = cv2.VideoWriter(
            loop_vid_path,
            fmt, frame_rate, size
        )
        args.input_video = loop_vid_path
        if length_sec > 0:
            # 出力動画の秒数が指定されている場合はループさせつつ動画を生成
            frame_idx = loop_pos[0]
            for _ in tqdm(range(int(length_sec * frame_rate))):
                video.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = video.read()
                loop_writer.write(frame)

                frame_idx += 1
                if frame_idx >= loop_pos[1] + (frame_count - side_frames):
                    frame_idx = loop_pos[0]
        else:
            # 出力動画の秒数が指定されていない場合はループ1回分の動画を生成
            for i in tqdm(range(loop_pos[0], loop_pos[1] + (frame_count - side_frames))):
                video.set(cv2.CAP_PROP_POS_FRAMES, i)
                ret, frame = video.read()
                loop_writer.write(frame)

        loop_writer.release()
        video.release()
        cv2.destroyAllWindows()

    if not args.only_make_loop:
        print('start to interpolate loop')
        loop_vid_path = interpolate_loop(args)

    return loop_vid_path


if __name__ == "__main__":
    _args = get_args()
    _ = loop_maker(_args)
