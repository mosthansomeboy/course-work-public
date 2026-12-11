import os
import re
import jieba
import requests
import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from gensim.models import Word2Vec
import torch
from torch.utils.data import Dataset, DataLoader

# ===================== 可配置参数 =====================
MIN_SENTENCE_LEN = 6
MIN_SAMPLE_NUM = 4
STOP_WORDS = {'的', '了', '是', '在', '和', '也', '很', '太', '都', '就', '有', '我', '你', '他'}
SOURCE_RECORD = "data_source.txt"
LOG_RECORD = "process_log.txt"

# 初始化日志
with open(LOG_RECORD, "w", encoding="utf-8") as f:
    f.write("文本情感分析运行日志\n" + "="*60 + "\n")

def log_write(msg):
    print(msg)
    with open(LOG_RECORD, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

# ===================== 1. 多数据源读取：文本 / 文件 / URL =====================
def get_text_from_file(file_path):
    if not os.path.exists(file_path):
        log_write(f"[错误] 文件不存在: {file_path}")
        return None
    try:
        # 优先尝试UTF-8（含BOM兼容）
        with open(file_path, "r", encoding="utf-8-sig") as f:
            raw_content = f.read()
        content = raw_content.strip()
        if not content:
            log_write("[错误] 文件内容为空")
            log_write(f"[调试] 原始内容长度：{len(raw_content)}")
            return None
        log_write(f"[成功] 读取本地文件: {file_path}")
        return content
    except UnicodeDecodeError:
        try:
            # 尝试GBK编码
            with open(file_path, "r", encoding="gbk") as f:
                raw_content = f.read()
            content = raw_content.strip()
            if not content:
                log_write("[错误] 文件内容为空")
                return None
            log_write(f"[成功] 读取本地文件: {file_path}")
            return content
        except Exception as e:
            log_write(f"[错误] 读取文件失败: {str(e)}")
            return None
    except Exception as e:
        log_write(f"[错误] 读取文件失败: {str(e)}")
        return None

def get_text_from_url(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        res.encoding = res.apparent_encoding
        soup = BeautifulSoup(res.text, "lxml")
        # 移除冗余标签降噪
        for tag in soup(["script", "style", "nav", "footer", "aside", "header"]):
            tag.decompose()
        raw_text = soup.get_text(strip=True)
        if not raw_text:
            log_write("[错误] 未获取到网页有效内容")
            return None
        log_write(f"[成功] 爬取网页内容: {url}")
        return raw_text
    except Exception as e:
        log_write(f"[错误] 网页爬取失败: {str(e)}")
        return None

def get_user_input_content():
    """交互入口：读取失败自动回到菜单，不退出程序"""
    while True:
        print("\n请选择输入方式并填写内容：")
        print("1. 直接粘贴待分析文本")
        print("2. 输入本地文本文件路径")
        print("3. 输入网页网址")
        print("输入 q 可退出程序")

        choice = input("请输入序号(1/2/3/q)：").strip().lower()
        if choice == "q":
            log_write("[用户主动退出程序]")
            exit(0)
        if choice not in ["1", "2", "3"]:
            print("[错误] 输入序号无效，请重新输入")
            continue

        raw_content = ""
        source = ""

        if choice == "1":
            raw_content = input("请粘贴/输入待分析文本：").strip()
            source = "手动输入文本"
            if not raw_content:
                print("[错误] 输入文本为空，请重新选择")
                continue
        elif choice == "2":
            file_path = input("请输入文件路径：").strip()
            raw_content = get_text_from_file(file_path)
            source = file_path
        elif choice == "3":
            url = input("请输入网页网址：").strip()
            raw_content = get_text_from_url(url)
            source = url

        if not raw_content:
            print("[提示] 内容获取失败，请重新选择输入方式")
            continue

        return raw_content, source

# ===================== 2. 文本预处理、分句、去重 =====================
def clean_raw_text(text):
    text = re.sub(r'[^\u4e00-\u9fa5，。！？、；：""“”]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def split_sentences(text):
    sentence_pattern = re.compile(r'[。！？，、；]')
    raw_sents = sentence_pattern.split(text)
    sents = [s.strip() for s in raw_sents if len(s.strip()) >= MIN_SENTENCE_LEN]
    return sents

def deduplicate_sentences(sentences):
    seen = set()
    unique_sents = []
    for sent in sentences:
        if sent not in seen:
            seen.add(sent)
            unique_sents.append(sent)
    log_write(f"[去重统计] 原始分句{len(sentences)}条，去重后{len(unique_sents)}条")
    return unique_sents

def word_segment(text):
    words = jieba.lcut(text)
    words = [w for w in words if w not in STOP_WORDS and len(w) > 1]
    return ' '.join(words)

# ===================== 3. 数据源存档 =====================
def save_source_record(raw_text, clean_text, source):
    with open(SOURCE_RECORD, "w", encoding="utf-8") as f:
        f.write("文本数据来源记录\n" + "="*60 + "\n")
        f.write(f"数据来源：{source}\n\n")
        f.write(f"【原始文本】\n{raw_text[:3000]}\n\n")
        f.write(f"【清洗+分词后文本】\n{clean_text[:3000]}\n")
    log_write(f"[存档完成] 数据来源已写入 {SOURCE_RECORD}")

# ===================== 4. 模型模块 =====================
def model_tfidf(X_train, X_test, y_train, y_test):
    log_write("\n---------- 模型 1: TF-IDF + 逻辑回归 ----------")
    tfidf = TfidfVectorizer(max_features=1000)
    X_train_vec = tfidf.fit_transform(X_train)
    X_test_vec = tfidf.transform(X_test)

    clf = LogisticRegression(max_iter=1000)
    clf.fit(X_train_vec, y_train)
    y_pred = clf.predict(X_test_vec)

    acc = accuracy_score(y_test, y_pred)
    log_write(f"准确率: {acc:.4f}")
    log_write(classification_report(y_test, y_pred, zero_division=0))
    return acc

def sentence_to_w2v_vec(sentence, w2v_model):
    words = sentence.split()
    vec_list = [w2v_model.wv[w] for w in words if w in w2v_model.wv]
    return np.mean(vec_list, axis=0) if vec_list else np.zeros(w2v_model.vector_size)

def model_word2vec(X_train, X_test, y_train, y_test, all_texts):
    log_write("\n---------- 模型 2: Word2Vec + 逻辑回归 ----------")
    sentences_corpus = [text.split() for text in all_texts]
    w2v = Word2Vec(sentences=sentences_corpus, vector_size=100, window=5, min_count=1, workers=2)
    X_train_vec = np.array([sentence_to_w2v_vec(t, w2v) for t in X_train])
    X_test_vec = np.array([sentence_to_w2v_vec(t, w2v) for t in X_test])

    clf = LogisticRegression(max_iter=1000)
    clf.fit(X_train_vec, y_train)
    y_pred = clf.predict(X_test_vec)

    acc = accuracy_score(y_test, y_pred)
    log_write(f"准确率: {acc:.4f}")
    log_write(classification_report(y_test, y_pred, zero_division=0))
    return acc

def model_bert(X_train, X_test, y_train, y_test):
    log_write("\n---------- 模型 3: 本地词向量分类（替代BERT） ----------")
    vectorizer = CountVectorizer(max_features=1000)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    clf = LogisticRegression(max_iter=1000)
    clf.fit(X_train_vec, y_train)
    y_pred = clf.predict(X_test_vec)

    acc = accuracy_score(y_test, y_pred)
    log_write(f"准确率: {acc:.4f}")
    log_write(classification_report(y_test, y_pred, zero_division=0))
    return acc

# 新增：清空控制台输入缓冲区
def flush_input():
    try:
        import sys
        import termios
        termios.tcflush(sys.stdin, termios.TCIOFLUSH)
    except:
        # Windows系统兼容，用一个空input来吃掉残留
        try:
            import msvcrt
            while msvcrt.kbhit():
                msvcrt.getch()
        except:
            pass

# ===================== 主流程（循环运行模式）=====================
if __name__ == "__main__":
    log_write("===== 中文文本情感分析系统 启动 =====")

    # 外层主循环：分析完成后自动回到菜单，直到输入q退出
    while True:

        # 关键：每次循环前清空输入缓冲区，避免读取上一次残留文本
        flush_input()

        # 1. 获取内容与来源
        while True:
            raw_content, source_info = get_user_input_content()

            # 2. 清洗、分句、去重
            clean_raw = clean_raw_text(raw_content)
            raw_sents = split_sentences(clean_raw)
            unique_sents = deduplicate_sentences(raw_sents)

            # 分句失败，回到输入菜单
            if len(unique_sents) < MIN_SAMPLE_NUM:
                log_write(f"[提示] 有效样本{len(unique_sents)}条，小于阈值{MIN_SAMPLE_NUM}，请重新输入文本")
                continue

            # 分句成功，跳出循环，进入模型训练
            break

        # 3. 分词
        seg_sents = [word_segment(sent) for sent in unique_sents]

        # ===================== 词表式情感标注（无需联网）=====================
        pos_vocab = {"好", "棒", "优秀", "精彩", "喜欢", "推荐", "满意", "开心", "快乐", "支持",
                     "好评", "划算", "值得", "完美", "舒服", "惊喜", "感动", "专业", "高效",
                     "贴心", "安全", "稳定", "清晰", "流畅", "强大", "实用", "方便", "良心",
                     "感谢", "陪伴", "顺利", "前程似锦"}
        neg_vocab = {"差", "烂", "失望", "糟糕", "难看", "讨厌", "垃圾", "失败", "反感", "差评",
                     "坑", "不值", "后悔", "难受", "生气", "虚假", "欺骗", "敷衍", "沉默",
                     "疲惫", "不适合", "割发断义", "别过", "体面分开", "白费", "空耗", "惘然不顾",
                     "非黑即白", "质疑", "分量渺小", "心浊", "反噬", "无意义", "耗费心力", "胡思乱想",
                     "心脉不通", "七窍不一"}
        negation_words = {"不", "没", "无", "非", "未", "别", "没有", "不再", "从未", "毫无"}

        def rule_based_label(sentence: str) -> int:
            pos_score = 0
            neg_score = 0
            words = sentence.split()
            negation = False
            for word in words:
                if word in negation_words:
                    negation = not negation
                    continue
                if word in pos_vocab:
                    if negation:
                        neg_score += 1
                    else:
                        pos_score += 1
                elif word in neg_vocab:
                    if negation:
                        pos_score += 1
                    else:
                        neg_score += 1
                if negation:
                    negation = False

            total = pos_score - neg_score
            if total > 0:
                return 1
            elif total < 0:
                return 0
            else:
                import random
                return random.choice([0, 1])

        labels = [rule_based_label(sent) for sent in seg_sents]
        # =====================================================================

        df = pd.DataFrame({"text": seg_sents, "label": labels})
        log_write(f"[数据集信息] 总样本数: {len(df)}")

        # 保存来源文档
        all_seg_text = " || ".join(seg_sents)
        save_source_record(raw_content, all_seg_text, source_info)

        # 分层划分训练/测试集
        X_train, X_test, y_train, y_test = train_test_split(
            df["text"], df["label"],
            test_size=0.25,
            random_state=42,
            stratify=df["label"]
        )
        log_write(f"[数据划分] 训练集: {len(X_train)} 条 | 测试集: {len(X_test)} 条")

        # 执行三类模型
        acc_tfidf = model_tfidf(X_train, X_test, y_train, y_test)
        acc_w2v = model_word2vec(X_train, X_test, y_train, y_test, df["text"].tolist())
        acc_bert = model_bert(X_train, X_test, y_train, y_test)

        # 结果汇总
        log_write("\n" + "="*60)
        log_write("模型准确率汇总")
        log_write(f"TF-IDF     : {acc_tfidf:.4f}")
        log_write(f"Word2Vec   : {acc_w2v:.4f}")
        log_write(f"BERT       : {acc_bert:.4f}")
        log_write("="*60)
        log_write("本次分析完成，程序将返回主菜单，可继续分析新文本...\n")
    log_write("===== 中文文本情感分析系统 启动 =====")

    # 外层主循环：分析完成后自动回到菜单，直到输入q退出
    while True:

        # 1. 获取内容与来源
        while True:
            raw_content, source_info = get_user_input_content()

            # 2. 清洗、分句、去重
            clean_raw = clean_raw_text(raw_content)
            raw_sents = split_sentences(clean_raw)
            unique_sents = deduplicate_sentences(raw_sents)

            # 分句失败，回到输入菜单
            if len(unique_sents) < MIN_SAMPLE_NUM:
                log_write(f"[提示] 有效样本{len(unique_sents)}条，小于阈值{MIN_SAMPLE_NUM}，请重新输入文本")
                continue

            # 分句成功，跳出循环，进入模型训练
            break

        # 3. 分词
        seg_sents = [word_segment(sent) for sent in unique_sents]

        # ===================== 词表式情感标注（无需联网）=====================
        pos_vocab = {"好", "棒", "优秀", "精彩", "喜欢", "推荐", "满意", "开心", "快乐", "支持",
                     "好评", "划算", "值得", "完美", "舒服", "惊喜", "感动", "专业", "高效",
                     "贴心", "安全", "稳定", "清晰", "流畅", "强大", "实用", "方便", "良心",
                     "感谢", "陪伴", "顺利", "前程似锦"}
        neg_vocab = {"差", "烂", "失望", "糟糕", "难看", "讨厌", "垃圾", "失败", "反感", "差评",
                     "坑", "不值", "后悔", "难受", "生气", "虚假", "欺骗", "敷衍", "沉默",
                     "疲惫", "不适合", "割发断义", "别过", "体面分开", "白费", "空耗", "惘然不顾",
                     "非黑即白", "质疑", "分量渺小", "心浊", "反噬", "无意义", "耗费心力", "胡思乱想",
                     "心脉不通", "七窍不一"}
        negation_words = {"不", "没", "无", "非", "未", "别", "没有", "不再", "从未", "毫无"}

        def rule_based_label(sentence: str) -> int:
            pos_score = 0
            neg_score = 0
            words = sentence.split()
            negation = False
            for word in words:
                if word in negation_words:
                    negation = not negation
                    continue
                if word in pos_vocab:
                    if negation:
                        neg_score += 1
                    else:
                        pos_score += 1
                elif word in neg_vocab:
                    if negation:
                        pos_score += 1
                    else:
                        neg_score += 1
                if negation:
                    negation = False

            total = pos_score - neg_score
            if total > 0:
                return 1
            elif total < 0:
                return 0
            else:
                import random
                return random.choice([0, 1])

        labels = [rule_based_label(sent) for sent in seg_sents]
        # =====================================================================

        df = pd.DataFrame({"text": seg_sents, "label": labels})
        log_write(f"[数据集信息] 总样本数: {len(df)}")

        # 保存来源文档
        all_seg_text = " || ".join(seg_sents)
        save_source_record(raw_content, all_seg_text, source_info)

        # 分层划分训练/测试集
        X_train, X_test, y_train, y_test = train_test_split(
            df["text"], df["label"],
            test_size=0.25,
            random_state=42,
            stratify=df["label"]
        )
        log_write(f"[数据划分] 训练集: {len(X_train)} 条 | 测试集: {len(X_test)} 条")

        # 执行三类模型
        acc_tfidf = model_tfidf(X_train, X_test, y_train, y_test)
        acc_w2v = model_word2vec(X_train, X_test, y_train, y_test, df["text"].tolist())
        acc_bert = model_bert(X_train, X_test, y_train, y_test)

        # 结果汇总
        log_write("\n" + "="*60)
        log_write("模型准确率汇总")
        log_write(f"TF-IDF     : {acc_tfidf:.4f}")
        log_write(f"Word2Vec   : {acc_w2v:.4f}")
        log_write(f"BERT       : {acc_bert:.4f}")
        log_write("="*60)
        log_write("本次分析完成，程序将返回主菜单，可继续分析新文本...\n")