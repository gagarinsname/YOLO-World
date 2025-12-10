_base_ = ('../../third_party/mmyolo/configs/yolov8/'
          'yolov8_l_syncbn_fast_8xb16-500e_coco.py')
custom_imports = dict(imports=['yolo_world'], allow_failed_imports=False)

# hyper-parameters
num_classes = 4
# num_training_classes = 1
max_epochs = 80  # Maximum training epochs
close_mosaic_epochs = 10
save_epoch_intervals = 1
text_channels = 512
neck_embed_channels = [128, 256, _base_.last_stage_out_channels // 2]
neck_num_heads = [4, 8, _base_.last_stage_out_channels // 2 // 32]
base_lr = 1e-3 # 2e-4
weight_decay = 0.0005 # 0.05
train_batch_size_per_gpu = 8
load_from = "pretrained/l_640_stage1_o365v1+goldG+cclitev2_notext-7d280586.pth"
persistent_workers = False
# model settings
model = dict(
    type='SimpleYOLOWorldDetector',
    mm_neck=True,
    num_train_classes=num_classes,
    num_test_classes=num_classes,
    # embedding_path='embeddings/clip_vit_b32_coco_80_embeddings.npy',
    # num_prompts=80,
    embedding_path='',
    num_prompts=num_classes,
    prompt_dim=text_channels,
    freeze_prompt=False,
    data_preprocessor=dict(type='YOLOv5DetDataPreprocessor'),
    backbone=dict(
        _delete_=True,
        type='MultiModalYOLOBackbone',
        text_model=None,
        image_model={{_base_.model.backbone}},
        frozen_stages=4,
        with_text_model=False
    ),
    neck=dict(
        type='YOLOWorldPAFPN',
        freeze_all=True,
        guide_channels=text_channels,
        embed_channels=neck_embed_channels,
        num_heads=neck_num_heads,
        block_cfg=dict(type='MaxSigmoidCSPLayerWithTwoConv')),
    bbox_head=dict(
        type='YOLOWorldHead',
        head_module=dict(
            type='YOLOWorldHeadModule',
            freeze_all=True,
            use_bn_head=True,
            embed_dims=text_channels,
            num_classes=num_classes
        )
    ),
    train_cfg=dict(assigner=dict(num_classes=num_classes))
)

ds_metainfo = {
    "classes": ('Bud-Sprouted', 'Defected potato', 'Diseased-fungal-damaged', 'Good'),
    'palette': ((220, 20, 60),(20, 220, 60),(60, 220, 20),(60, 20, 220))
}
# dataset settings
train_dataset = dict(
    type='YOLOv5CocoDataset',
    ann_file="../../annotations/train_coco.json",
    data_root="/data/korlan/potato_dataset/images/train",
    metainfo=ds_metainfo,
    data_prefix=dict(img=''),
    filter_cfg=dict(filter_empty_gt=False, min_size=32),
    pipeline=_base_.train_pipeline
)

train_dataloader = dict(
    persistent_workers=persistent_workers,
    batch_size=train_batch_size_per_gpu,
    collate_fn=dict(type='yolow_collate'),
    dataset=train_dataset
)

img_scale = (640, 640)  # width, height
test_pipeline = [
    dict(type='LoadImageFromFile', backend_args=_base_.backend_args),
    dict(type='LoadAnnotations', with_bbox=True, _scope_='mmdet'),
    dict(type='YOLOv5KeepRatioResize', scale=img_scale),
    dict(
        type='LetterResize',
        scale=img_scale,
        allow_scale_up=False,
        pad_val=dict(img=114)),
    dict(
        type='mmdet.PackDetInputs',
        meta_keys=('img_id', 'img_path', 'ori_shape', 'img_shape',
                   'scale_factor', 'pad_param'))
]

val_dataset = dict(
    type='YOLOv5CocoDataset',
    ann_file="../../annotations/val_coco.json",
    data_root="/data/korlan/potato_dataset/images/val",
    metainfo=ds_metainfo,
    data_prefix=dict(img=''),
    filter_cfg=dict(filter_empty_gt=False, min_size=32),
    pipeline=test_pipeline
)

val_dataloader = dict(dataset=val_dataset)
test_dataloader = val_dataloader
# training settings
default_hooks = dict(
    param_scheduler=dict(
        scheduler_type='linear',
        lr_factor=0.01,
        max_epochs=max_epochs
    ),
    checkpoint=dict(
        max_keep_ckpts=-1,
        save_best=None,
        interval=save_epoch_intervals
    )
)
custom_hooks = [
    dict(
        type='EMAHook',
        ema_type='ExpMomentumEMA',
        momentum=0.0001,
        update_buffers=True,
        strict_load=False,
        priority=49
    ),
    dict(
        type='mmdet.PipelineSwitchHook',
        switch_epoch=max_epochs - close_mosaic_epochs,
        switch_pipeline=_base_.train_pipeline_stage2,
    )
]
train_cfg = dict(
    max_epochs=max_epochs,
    val_interval=1,
    dynamic_intervals=[
        ((max_epochs - close_mosaic_epochs),
         _base_.val_interval_stage2)
    ]
 )

optim_wrapper = dict(
    optimizer=dict(
        _delete_=True,
        type='AdamW',
        lr=base_lr,
        weight_decay=weight_decay,
        batch_size_per_gpu=train_batch_size_per_gpu
    ),
    paramwise_cfg=dict(
        custom_keys={
            'backbone.text_model': dict(lr_mult=0.01),
            'logit_scale': dict(weight_decay=0.0),
            'embeddings': dict(weight_decay=0.0)
        },
    ),
    constructor='YOLOWv5OptimizerConstructor'
)
val_ann_file="/data/korlan/potato_dataset/annotations/val_coco.json"
# evaluation settings
val_evaluator = dict(
    _delete_=True,
    type='mmdet.CocoMetric',
    proposal_nums=(100, 1, 10),
    ann_file=val_ann_file,
    metric='bbox'
)
