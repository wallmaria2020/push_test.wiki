import os
import cv2
import argparse
import numpy as np
from tqdm import tqdm

# os.environ['CUDA_DEVICE_ORDER'] = "PCI_BUS_ID"
# os.environ['CUDA_VISIBLE_DEVICES'] = args.gpu

import torch
from torch.nn import functional as F
import warnings
warnings.filterwarnings("ignore")


def interpolate_loop(_args):
    args = _args

    os.environ['CUDA_DEVICE_ORDER'] = "PCI_BUS_ID"
    os.environ['CUDA_VISIBLE_DEVICES'] = args.gpu

    ### initialize ###
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if torch.cuda.is_available():
        torch.set_grad_enabled(False)
        torch.backends.cudnn.enabled = True
        torch.backends.cudnn.benchmark = True

    assert (not args.input_video is None)
    if not args.input_video is None:
        args.png = True

    from model.RIFE_HD import Model
    model = Model()
    model.load_model(os.path.join(os.path.dirname(__file__), 'rife/train_log'), -1)
    # model.load_model('./train_log', -1)
    model.eval()
    model.device()

    if not args.input_video is None:
        videoCapture = cv2.VideoCapture(args.input_video)
        fps = videoCapture.get(cv2.CAP_PROP_FPS)
        tot_frame = int(videoCapture.get(cv2.CAP_PROP_FRAME_COUNT))
        if args.fps is None:
            fpsNotAssigned = True
            args.fps = int(np.round(fps))
        else:
            fpsNotAssigned = False
        ret, lastframe = videoCapture.read()
        lastframe = lastframe[:, :, ::-1].copy()
        fourcc = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
        basename = os.path.basename(args.input_video)
        base, ext = os.path.splitext(basename)

        video_path_wo_ext, ext = os.path.splitext(args.input_video)
        print('{}{}, {} frames in total, {}FPS to {}FPS'.format(video_path_wo_ext, args.ext, tot_frame, fps, args.fps))
        if args.png == False and fpsNotAssigned == True and not args.skip:
            print("The audio will be merged after interpolation process")
        else:
            print("Will not merge audio because using png, fps or skip flag!")
    else:
        videogen = []
        for f in os.listdir(args.img):
            if 'png' in f:
                videogen.append(f)
        tot_frame = len(videogen)
        videogen.sort(key= lambda x:int(x[:-4]))
        lastframe = cv2.imread(os.path.join(args.img, videogen[0]))[:, :, ::-1].copy()
        videogen = videogen[1:]
    h, w, _ = lastframe.shape
    vid_out = None

    out_vid_path = os.path.join(args.output_dir, base + '_interpolate' + args.ext)
    vid_out = cv2.VideoWriter(out_vid_path, fourcc, args.fps, (w, h))
    print(args.fps)
    ###############

    if args.UHD:
        ph = ((h - 1) // 64 + 1) * 64
        pw = ((w - 1) // 64 + 1) * 64
    else:
        ph = ((h - 1) // 32 + 1) * 32
        pw = ((w - 1) // 32 + 1) * 32
    padding = (0, pw - w, 0, ph - h)

    final_frame, front_l, back_l = build_loop_list(args, videoCapture, lastframe, tot_frame)

    ### 補完する2フレームのtensor作成と前処理 ###
    I0 = torch.from_numpy(np.transpose(final_frame, (2,0,1))).to(device, non_blocking=True).unsqueeze(0).float() / 255.
    I0 = F.pad(I0, padding)
    I1 = torch.from_numpy(np.transpose(lastframe, (2,0,1))).to(device, non_blocking=True).unsqueeze(0).float() / 255.
    I1 = F.pad(I1, padding)

    diff = (F.interpolate(I0, (16, 16), mode='bilinear', align_corners=False)
            - F.interpolate(I1, (16, 16), mode='bilinear', align_corners=False)).abs()
    #########################################

    ### フレーム補完の推論 ####
    if diff.mean() > 0.2:
        print('large_mean')
        output = []
        for i in range((2 ** args.exp) - 1):
            output.append(I0)
    else:
        output = make_inference(model, I0, I1, args.exp, args)
    #################

    # 動画の書き込み
    video_write(vid_out, front_l, back_l, output, args)
    videoCapture.release()
    vid_out.release()

    print('process done')

    return out_vid_path


def video_write(vid_out, fronts, backs, output, args):
    h, w, _ = fronts[0].shape
    if args.loop_in_mid:
        # 後半の動画を書き込み
        for frame in backs:
            vid_out.write(frame[:, :, ::-1])
        # loopのつなぎ目を書き込み
        for i, mid in enumerate(output):
            mid = (((mid[0] * 255.).byte().cpu().numpy().transpose(1, 2, 0)))
            vid_out.write(mid[:h, :w, ::-1])
            # cv2.imwrite('loop_out/frame/{:0>7d}.png'.format(i), mid[:, :, ::-1])
        # 前半の動画を書き込み
        for i, frame in enumerate(fronts):
            vid_out.write(frame[:, :, ::-1])
    else:
        # 前半の動画を書き込み
        for i, frame in enumerate(fronts):
            vid_out.write(frame[:, :, ::-1])
        # 後半の動画を書き込み
        for frame in backs:
            vid_out.write(frame[:, :, ::-1])
        # loopのつなぎ目を書き込み
        for i, mid in enumerate(output):
            mid = (((mid[0] * 255.).byte().cpu().numpy().transpose(1, 2, 0)))
            vid_out.write(mid[:h, :w, ::-1])
            # cv2.imwrite('loop_out/frame/{:0>7d}.png'.format(i), mid[:, :, ::-1])


def transferAudio(sourceVideo, targetVideo):
    import shutil
    import moviepy.editor
    tempAudioFileName = "./temp/audio.mkv"

    # split audio from original video file and store in "temp" directory
    if True:

        # clear old "temp" directory if it exits
        if os.path.isdir("temp"):
            # remove temp directory
            shutil.rmtree("temp")
        # create new "temp" directory
        os.makedirs("temp")
        # extract audio from video
        os.system("ffmpeg -y -i " + sourceVideo + " -c:a copy -vn " + tempAudioFileName)

    os.rename(targetVideo, "noAudio_"+targetVideo)
    # combine audio file and new video file
    os.system("ffmpeg -y -i " + "noAudio_"+targetVideo + " -i " + tempAudioFileName + " -c copy " + targetVideo)

    if os.path.getsize(targetVideo) == 0: # if ffmpeg failed to merge the video and audio together try converting the audio to mp3
        tempAudioFileName = "./temp/audio.mp3"
        os.system("ffmpeg -y -i " + sourceVideo + " -c:a mp3 -vn " + tempAudioFileName)
        os.system("ffmpeg -y -i " + "noAudio_"+targetVideo + " -i " + tempAudioFileName + " -c copy " + targetVideo)
        if (os.path.getsize(targetVideo) == 0): # if mp3 not supported by selected format
            os.rename("noAudio_"+targetVideo, targetVideo)
            print("Audio transfer failed. Interpolated video will have no audio")
        else:
            print("Lossless audio transfer failed. Audio was transcoded to mp3 instead.")

            # remove audio-less video
            os.remove("noAudio_"+targetVideo)
    else:
        os.remove("noAudio_"+targetVideo)

    # remove temp directory
    shutil.rmtree("temp")


def build_loop_list(user_args, videogen, start_frame, tot_frame):
    front_l = [start_frame]
    back_l = []
    final_frame = start_frame
    i = 1
    while(1):
        ret, frame = videogen.read()
        if frame is None:
            back_l = back_l[:-1]
            break
        i += 1
        frame = frame[:, :, ::-1].copy()
        final_frame = frame
        if i < tot_frame // 2:
            front_l.append(frame)
        elif i >= tot_frame // 2:
            back_l.append(frame)
    return final_frame, front_l, back_l


def make_inference(model, I0, I1, exp, args):
    middle = model.inference(I0, I1, args.UHD)
    if exp == 1:
        return [middle]
    first_half = make_inference(model, I0, middle, exp=exp - 1, args=args)
    second_half = make_inference(model, middle, I1, exp=exp - 1, args=args)
    return [*first_half, middle, *second_half]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    # loop maker
    parser.add_argument("input_video", type=str)
    parser.add_argument('--side_frames', '-S', default=200, type=int)
    parser.add_argument('--output_length_sec', '-L', default=-1, type=int)
    # rife
    parser.add_argument('--gpu_id', dest='gpu', type=str, default='0')
    parser.add_argument('--UHD', dest='UHD', action='store_true', help='support 4k video')
    parser.add_argument('--skip', dest='skip', action='store_true', help='whether to remove static frames before processing')
    parser.add_argument('--fps', dest='fps', type=int, default=30)
    parser.add_argument('--png', dest='png', action='store_true', help='whether to vid_out png format vid_outs')
    parser.add_argument('--ext', dest='ext', type=str, default='mp4', help='vid_out video extension')
    parser.add_argument('--exp', dest='exp', type=int, default=1)
    parser.add_argument('--loop_in_mid', action='store_true')

    _args = parser.parse_args()

    interpolate_loop(_args)
