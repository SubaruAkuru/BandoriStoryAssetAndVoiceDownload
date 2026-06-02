import os
import requests
import time
import json
from os.path import join

# 保存位置的路径 - 需要根据实际路径修改
path = "D:\\Your\\Path"
outputFolder = join(path, "output")


def getFileContent(filename: str):
    """
    读取JSON文件并解析
    :param filename: 文件路径
    :return: 解析后的JSON对象
    """
    with open(filename, 'r', encoding='UTF-8') as f:
        content = f.read()
        content = json.loads(content)
    return content


def getDataContent(url: str, maxTryTimes=5):
    """
    从URL下载二进制数据，支持重试
    :param url: 请求地址
    :param maxTryTimes: 最大重试次数
    :return: 二进制数据或None
    """
    flag = False
    for i in range(maxTryTimes):
        try:
            print(url)
            d = requests.get(url)
            d = d.content
            flag = True
        except:
            print(f"Get {url} failed! This is the try-{i}/{maxTryTimes}")
            time.sleep(15)
        if flag:
            break
    if flag:
        return d
    else:
        print(f"Get {url} failed!")
        return None


def fileListGen(charaName: str, nameRomaji: str):
    """
    生成指定角色的台词列表文件
    遍历所有剧情的.asset文件，提取该角色的所有对白和对应的语音ID

    :param charaName: 角色日文名（如 '燈'）
    :param nameRomaji: 角色罗马音名（如 'tomori'）
    """
    folderNames = ["主线剧情.asset", "乐队剧情.asset", "卡牌剧情.asset", "场景对话.asset", "活动剧情.asset"]
    outPath = join(outputFolder, nameRomaji)
    fileListFilePath = join(outPath, f"{nameRomaji}_mp3.txt")
    try:
        os.makedirs(join(outPath, f"{nameRomaji}_mp3"))
    except:
        pass
    with open(fileListFilePath, "a", encoding='UTF-8') as f:
        for i in range(0, len(folderNames)):
            dataNames = os.listdir(join(path, folderNames[i]))
            for name in dataNames:
                d = getFileContent(join(path, folderNames[i], name))
                dtd = d["Base"]['talkData']
                for td in dtd:
                    names = td["windowDisplayName"]
                    if names == charaName and td["voices"] and td["body"].find("{{userName}}") == -1:
                        f.write(join(nameRomaji, td["voices"][0]["voiceId"]))
                        f.write("".join([".mp3|", td["body"].replace("\n", ""), "\n"]))


def mp3get(nameRomaji: str):
    """
    下载指定角色的语音MP3文件
    :param nameRomaji: 角色罗马音名
    """
    with open(join(outputFolder, nameRomaji, f"{nameRomaji}_mp3.txt"), encoding='utf-8') as f:
        wavNeeded = [l[l.find(os.path.sep) + 1: l.find("|")] for l in f.readlines()]
    with open("voices.txt", 'r', encoding='utf-8') as f:
        allWaves = f.readlines()

    ripDict = {}
    for wav in allWaves:
        wavL = wav.split("/")
        ripDict[wavL[-1][:-1:]] = "https://bestdori.com/assets/jp/sound/voice/scenario/" + wav[:-1:]

    des = join(outputFolder, nameRomaji, f"{nameRomaji}_mp3")
    mp3got = os.listdir(des)
    i = 0
    for wav in wavNeeded:
        i += 1
        getMp3Name = "".join([wav[:-4:], ".mp3"])
        if getMp3Name in ripDict and getMp3Name not in mp3got:
            data = getDataContent(ripDict[getMp3Name], maxTryTimes=3)
            if data is not None:
                with open(join(des, getMp3Name), 'wb') as f:
                    f.write(data)
            else:
                print(f"Cannot get {ripDict[getMp3Name]}!")
        print(f"{i} / {len(wavNeeded)}")


def allCharaFileListGen():
    """
    为所有角色生成台词列表文件
    包含各乐队的成员以及麻里奈
    """
    charaList = ['香澄', 'たえ', 'りみ', '沙綾', '有咲',
                 '蘭', 'モカ', 'ひまり', '巴', 'つぐみ',
                 '彩', '日菜', '千聖', '麻弥', 'イヴ',
                 'こころ', '薫', 'はぐみ', '花音', '美咲',
                 '友希那', '紗夜', 'リサ', 'あこ', '燐子',
                 'レイヤ', 'ロック', 'マスキング', 'パレオ', 'チュチュ',
                 'ましろ', '透子', '七深', 'つくし', '瑠唯',
                 '燈', '愛音', '楽奈', '立希', 'そよ',
                 'まりな']
    romajiList = ['kasumi', 'tae', 'rimi', 'saya', 'arisa',
                  'ran', 'moca', 'himari', 'tomoe', 'tsugumi',
                  'aya', 'hina', 'chisato', 'maya', 'eve',
                  'kokoro', 'kaoru', 'hagumi', 'kanon', 'misaki',
                  'yukina', 'sayo', 'lisa', 'ako', 'rinko',
                  'layer', 'lock', 'masking', 'pareo', 'chuchu',
                  'mashiro', 'toko', 'nanami', 'tsukushi', 'rui',
                  'tomori', 'anon', 'rana', 'taki', 'soyo',
                  'marina']
    for i in range(len(charaList)):
        print(f"{i} / {len(charaList)}")
        fileListGen(charaList[i], romajiList[i])


if __name__ == "__main__":
    # 为灯（高松燈）生成台词列表并下载语音
    # 这是一个示例，可以修改为其他角色或循环处理所有角色
    fileListGen('燈', 'tomori')
    mp3get('tomori')
