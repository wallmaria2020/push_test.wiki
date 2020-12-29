import argparse
import functools
import time


def get_args(input_video=None):
    parser = argparse.ArgumentParser()
    # loop maker
    parser.add_argument("input_video", type=str)
    parser.add_argument('--output_dir', type=str, default='.')
    parser.add_argument('--side_frames', '-S', default=200, type=int)
    parser.add_argument('--output_length_sec', '-L', default=-1, type=int)
    parser.add_argument('--interpolate', action='store_true')
    parser.add_argument('--only_make_loop', action='store_true')
    # rife
    parser.add_argument('--gpu_id', dest='gpu', type=str, default='0')
    parser.add_argument('--UHD', dest='UHD', action='store_true', help='support 4k video')
    parser.add_argument('--skip', dest='skip', action='store_true', help='whether to remove static frames before processing')
    parser.add_argument('--fps', dest='fps', type=int, default=30)
    parser.add_argument('--png', dest='png', action='store_true', help='whether to vid_out png format vid_outs')
    parser.add_argument('--ext', dest='ext', type=str, default='mp4', help='vid_out video extension')
    parser.add_argument('--exp', dest='exp', type=int, default=3)
    parser.add_argument('--loop_in_mid', action='store_true')
    if input_video is None:
        args = parser.parse_args()
    elif input_video is not None:
        args = parser.parse_args([input_video])
    # args = parser.parse_args()
    args.ext = '.' + args.ext
    return args


def benchmark(func):
    '''
    デコレートした関数の実行時間を計測する関数
    '''
    @functools.wraps(func)
    def Wrapper(*arg, **kw):
        stime = time.clock()
        ret = func(*arg, **kw)
        etime = time.clock()
        print('{0}: {1:,f}ms'.format(func.__name__, (etime - stime) * 1000))
        return ret
    return Wrapper
