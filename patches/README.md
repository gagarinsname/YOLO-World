These patches are crutches to fix version check errors in [MMCV](https://github.com/open-mmlab/mmcv) and [MMYOLO](https://github.com/open-mmlab/mmyolo) libraries.

- `mmcv_version.patch` modifies the version of MMVC from 2.2.0 to 2.1.9 in the `mmcv/version.py` file so that `mmdetection` doesn't throw an error
- `mmyolo_version.patch` modifies the version check inside of MMYOLO in `mmyolo/__init__.py` so that it handles max version of MMCV up to 2.2.0