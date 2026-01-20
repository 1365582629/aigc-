# config.py

ALI_ACCESS_KEY_ID = ""  # 或者 "在此填入你的Key"
ALI_ACCESS_KEY_SECRET = ""
IMAGE_HUB_TOKEN = "chv_Iv5Z_b4f86aa36e02713b9449ba09be55ca9993a41321a9255565f7ba136402bd81db_570f37cb412454cb4f47d1087bb8033d0537eac7b5ac1331d66574f6c81fe148"

DATABASE_URI = "mysql+pymysql://root:123456@localhost:3306/homework"  # 修改为实际数据库连接字符串

# 文本分类模型路径（本地路径）
TEXT_CLASSIFIER_MODEL_PATH = "./model_zoo/chatgpt-detector-roberta-chinese"

# 上传目录
UPLOAD_DIR_IMAGES = "static/images"
UPLOAD_DIR_TEXTS = "static/texts"
UPLOAD_DIR_AUDIOS = "static/audios"

JWT_SECRET_KEY  = "e003d2c0b5b9c7bf9d68ca4d85a21fe56f4a1839962d324927d8e5223ce8c738"

# config.py (新增OSS配置)
OSS_ACCESS_KEY_ID = ""  # 或者 "在此填入你的Key"
OSS_ACCESS_KEY_SECRET = ""
OSS_ENDPOINT = "oss-cn-hangzhou.aliyuncs.com"
OSS_BUCKET_NAME = "huangmingqi"
OSS_PREFIX = "uploads/images/"  # 可选：在Bucket中设置存储目录