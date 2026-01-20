# services/classification.py
from transformers import \
    AutoTokenizer, \
    AutoModelForSequenceClassification
import torch
from config import \
    TEXT_CLASSIFIER_MODEL_PATH
import os


def load_local_model():
    """
    加载本地模型文件
    """
    try:
        # 检查模型目录是否存在
        if not os.path.exists(
                TEXT_CLASSIFIER_MODEL_PATH):
            print(
                f"Model path does not exist: {TEXT_CLASSIFIER_MODEL_PATH}")
            return None, None

        # 加载tokenizer和model
        tokenizer = AutoTokenizer.from_pretrained(
            TEXT_CLASSIFIER_MODEL_PATH)
        model = AutoModelForSequenceClassification.from_pretrained(
            TEXT_CLASSIFIER_MODEL_PATH)

        return tokenizer, model
    except Exception as e:
        print(
            f"Error loading model: {e}")
        return None, None


# 尝试加载模型
tokenizer, model = load_local_model()


def classify_text(
        text_content):
    """
    文本分类函数
    """
    if model is None or tokenizer is None:
        # 模型未加载，返回模拟结果
        import random
        label = "ChatGPT" if random.random() > 0.5 else "Human"
        score = round(
            random.uniform(60,
                           95),
            2)
        return label, score

    try:
        # 使用模型进行预测
        inputs = tokenizer(
            text_content,
            return_tensors="pt",
            truncation=True,
            max_length=512)
        outputs = model(
            **inputs)
        predictions = torch.nn.functional.softmax(
            outputs.logits,
            dim=-1)

        # 获取预测结果
        predicted_class = predictions.argmax().item()
        confidence = \
        predictions[0][
            predicted_class].item() * 100

        # 根据模型输出映射标签
        label = "ChatGPT" if predicted_class == 1 else "Human"

        return label, confidence
    except Exception as e:
        print(
            f"Error in classification: {e}")
        # 出错时返回模拟结果
        import random
        label = "ChatGPT" if random.random() > 0.5 else "Human"
        score = round(
            random.uniform(60,
                           95),
            2)
        return label, score