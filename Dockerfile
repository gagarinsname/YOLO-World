FROM pytorch/pytorch:2.7.0-cuda12.8-cudnn9-devel

ENV FORCE_CUDA="1"
ENV MMCV_WITH_OPS=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip     \
    libgl1-mesa-glx \
    libsm6          \
    libxext6        \
    libxrender-dev  \
    libglib2.0-0    \
    git             \
    python3-dev     \
    python3-wheel

RUN pip3 install --upgrade pip wheel \
    && pip config set global.index-url https://pypi.org/simple \
    && pip3 install --no-cache-dir \
        gradio==5.6.0 \
        opencv-python==4.9.0.80 \
        supervision \
        setuptools \
        onnx \
        onnxsim

COPY ./third_party/mmcv /mmcv
RUN cd /mmcv && pip install -v . && cd -

# RUN pip install mmdet==3.3.0 \
#     pip install mmengine==0.10.6\
#     && pip install git+https://github.com/lvis-dataset/lvis-api \
#     && pip install numpy==1.23.5
# COPY ./third_party/mmyolo /mmyolo
# RUN cd /mmyolo && pip install -v . && cd -

COPY . /yolo
WORKDIR /yolo

RUN pip install -e .[demo]