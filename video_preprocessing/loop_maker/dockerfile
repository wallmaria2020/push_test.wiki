FROM nvidia/cuda:10.1-cudnn7-devel
#TODO
RUN apt update && apt install -y sudo git python-pip
RUN apt install -y software-properties-common
RUN apt install -y libsm6 libxext6 libxrender-dev
RUN apt install -y libpng-dev libfreetype6-dev
RUN apt install -y python3-dev python3-pip
RUN apt install -y tmux wget curl zip
RUN apt install -y libgl1-mesa-dev
RUN apt install  -y ffmpeg
#RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.5 2

RUN pip3 install -U pip
# RUN pip3 install torch==1.6.0+cu101 torchvision==0.7.0+cu101 -f https://download.pytorch.org/whl/torch_stable.html
# RUN pip3 install opencv-python
# RUN pip3 install numpy tqdm sk-video moviepy scipy
COPY requirements.txt ./
RUN pip3 install -r requirements.txt --no-cache-dir -f https://download.pytorch.org/whl/torch_stable.html

COPY . .

ENV LD_LIBRARY_PATH=LD_LIBRARY_PATH:/usr/local/cuda-10.1/compat
ENV PORT 5000
CMD exec gunicorn --bind :$PORT --workers 1 --threads 3 --timeout 300 api:app