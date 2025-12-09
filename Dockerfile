FROM nvidia/cuda:11.8.0-devel-ubuntu22.04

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
    && pip3 install torch==2.1.2+cu118 torchvision==0.16.2+cu118 torchaudio==2.1.2+cu118 --index-url https://download.pytorch.org/whl/cu118 \
    && pip3 install --no-cache-dir \
        gradio==5.6.0 \
        opencv-python==4.9.0.80 \
        supervision \
        mmengine==0.10.4 \
        setuptools \
        openmim \
        onnx \
        onnxsim
RUN pip install --no-cache-dir -e ./third_party/mmcv/
RUN pip install mmdet==3.3.0 \
    pip install mmengine==0.10.6\
    && pip install git+https://github.com/lvis-dataset/lvis-api \
    && pip install numpy==1.23.5

RUN pip install --no-cache-dir -e ./third_party/mmyolo

COPY . /yolo
WORKDIR /yolo

RUN pip install -e .[demo]