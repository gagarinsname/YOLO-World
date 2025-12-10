FROM pytorch/pytorch:2.7.0-cuda12.8-cudnn9-devel

RUN groupadd -r developer && \
    useradd -r -g developer -m -u 1000 developer

# 2. Убедиться, что рабочая директория принадлежит новому пользователю
# Это важно, чтобы избежать ошибок прав доступа
RUN chown -R developer:developer .

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
        python3-pip     \
        libgl1-mesa-glx \
        libsm6          \
        libxext6        \
        libxrender-dev  \
        libglib2.0-0    \
        git             \
        python3-dev     \
        python3-wheel

USER developer
RUN pip3 install --upgrade pip wheel \
    && pip config set global.index-url https://pypi.org/simple \
    && pip install --no-cache-dir \
        albumentations \
        gradio==5.6.0 \
        numpy==1.23.* \
        onnx \
        onnxsim \
        opencv-python==4.9.0.80 \
        supervision==0.19.0 \
        setuptools \
        timm==0.6.13 \
        transformers==4.33.0 \
        tokenizers


COPY ./third_party/mmcv /mmcv
COPY ./patches/mmcv_version.patch /mmcv
USER root
# git apply mmcv_version.patch &&
RUN cd /mmcv &&  MMCV_WITH_OPS=1 \
    FORCE_CUDA=1 \
    TORCH_CUDA_ARCH_LIST="8.0 8.6 8.9+PTX" \
    pip install -v --no-build-isolation . \
    && cd -

USER developer
RUN pip install mmdet==3.3.0
RUN pip install mmengine==0.10.6

USER root
COPY ./third_party/mmyolo /mmyolo
COPY ./patches/mmyolo_version.patch /mmyolo
# RUN cd /mmyolo && git apply mmyolo_version.patch && cd -
RUN cd /mmyolo && pip install --no-build-isolation -e . && cd -

COPY . /yoloworld
WORKDIR /yoloworld

RUN pip install -e .[demo]