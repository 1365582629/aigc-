import oss2
from config import \
    OSS_ACCESS_KEY_ID, \
    OSS_ACCESS_KEY_SECRET, \
    OSS_ENDPOINT, \
    OSS_BUCKET_NAME, \
    OSS_PREFIX


def upload_image_to_oss(
        image_file, filename):
    """上传图片到阿里云OSS，返回可访问的URL"""

    # 认证并初始化Bucket
    auth = oss2.Auth(
        OSS_ACCESS_KEY_ID,
        OSS_ACCESS_KEY_SECRET)
    bucket = oss2.Bucket(auth,
                         OSS_ENDPOINT,
                         OSS_BUCKET_NAME)

    # 构建OSS上的文件路径（可加入时间戳防止重名）
    import time
    file_ext = \
    filename.rsplit('.', 1)[
        1] if '.' in filename else 'jpg'
    object_name = f"{OSS_PREFIX}{int(time.time())}_{filename}"

    # 重置文件指针并上传
    image_file.stream.seek(0)
    result = bucket.put_object(
        object_name,
        image_file.stream)

    if result.status == 200:
        # 生成文件的HTTPS访问URL
        image_url = f"https://{OSS_BUCKET_NAME}.{OSS_ENDPOINT.replace('https://', '')}/{object_name}"
        return image_url, None  # 第二个返回值可设为删除凭证，此处暂留空
    else:
        raise Exception(
            f"OSS upload failed: {result.status}")