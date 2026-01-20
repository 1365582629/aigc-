# services/image_detection.py
from datetime import datetime
from models import DetectionResult
from models.database import db
from config import ALI_ACCESS_KEY_ID, ALI_ACCESS_KEY_SECRET
from alibabacloud_green20220302 import models as green_20220302_models
from alibabacloud_green20220302.client import Client as Green20220302Client
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_tea_util import models as util_models

def init_ali_client():
    config = open_api_models.Config(
        access_key_id=ALI_ACCESS_KEY_ID, access_key_secret=ALI_ACCESS_KEY_SECRET
    )
    config.endpoint = "green-cip.cn-shanghai.aliyuncs.com"
    return Green20220302Client(config)

def detect_image_aigc(content):
    client = init_ali_client()
    image_moderation_request = green_20220302_models.ImageModerationRequest(
        service="aigcDetector",
        service_parameters=f'{{"imageUrl":"{content.data}"}}',
    )
    runtime = util_models.RuntimeOptions()

    response = client.image_moderation_with_options(image_moderation_request, runtime)
    response_body = response.body.to_map()["Data"]
    label = response_body["Result"][0]["Label"]
    confidence = response_body["Result"][0]["Confidence"]
    return label, confidence