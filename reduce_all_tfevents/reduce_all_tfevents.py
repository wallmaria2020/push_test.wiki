"""
Truncate tensorflow events file.

See also:
https://www.tensorflow.org/api_docs/python/tf/train/summary_iterator
https://github.com/tensorflow/tensorflow/blob/r1.13/tensorflow/core/util/event.proto
https://github.com/tensorflow/tensorflow/blob/r1.13/tensorflow/core/framework/summary.proto
https://en.wikipedia.org/wiki/Protocol_Buffers
https://developers.google.com/protocol-buffers/docs/reference/python-generated
"""

import sys
import os
import re
import glob
import tensorflow as tf
import numpy as np
from tqdm import tqdm

def reduce_tfevents(Old_Tfevents_Path, New_Tfevents_Dir):
    path = Old_Tfevents_Path
    logdir = New_Tfevents_Dir
    filename_suffix = re.search(r"([0-9]+)", os.path.basename(path)).group()
    
    try:
        ### get total step
        total_step = 0
        for e in tf.train.summary_iterator(path):
            total_step = e.step

        ### set interval of remaining event
        interval = 0.1
        remain_step = np.array([total_step*interval*i for i in range(0, int(1/interval)+1)])
        remain_step_ind = 0

        with tf.summary.FileWriter(logdir, filename_suffix=filename_suffix) as summary_writer:
            new_e = tf.Event()
            old_e = tf.Event()
            for e in tf.train.summary_iterator(path):
                if new_e != tf.Event():
                    ### write event
                    summary_writer.add_event(new_e)
                old_e = e

                step = e.step
                if remain_step[remain_step_ind] <= step:
                    new_e = e
                    #print("{}, {}, {}".format(remain_step_ind,remain_step[remain_step_ind], step))
                    while remain_step_ind < len(remain_step) - 1 and remain_step[remain_step_ind] <= step:
                        remain_step_ind += 1
                else:        
                    if len(e.summary.value) > 0:
                        ### remove "image" field
                        remove_field = "image"
                        field_flag = np.array([not ei.HasField(remove_field) for ei in e.summary.value])
                        new_e_summary = tf.Summary(
                            value=list(np.array(e.summary.value)[field_flag]))
                        ### make new event
                        new_e = tf.Event(wall_time=e.wall_time, 
                                         step=step, 
                                         summary=new_e_summary)
                    else:
                        new_e = e
            ### write last event
            summary_writer.add_event(old_e)
            summary_writer.close()

        ### remove old tfevents
        os.remove(path)
    except tf.errors.DataLossError as e:
        print("Skipped: {}".format(path))

def reduce_all_tfevents(input_dir):
    search_path = os.path.join(input_dir, "**"+os.sep+"events.out.tfevents.*")
    tfevents_list = glob.glob(search_path, recursive=True)
    tfevents_list.sort()
    for file_path in tqdm(tfevents_list):
        old_tfevents = file_path
        new_tfevents_dir = os.path.dirname(file_path)
        reduce_tfevents(old_tfevents, new_tfevents_dir)
        
if __name__ == '__main__':
    args = sys.argv
    Input_Dir = args[1]
    reduce_all_tfevents(Input_Dir)
