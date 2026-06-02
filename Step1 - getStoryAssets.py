import requests
import os
import time
import json
from os.path import join

# 请求头，模拟浏览器访问
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 6.1; WOW64) AppleWebKit/535.1 (KHTML, like Gecko) Chrome/14.0.835.163 Safari/535.1/',
    'Referer': 'https://bestdori.com/',
    'Host': 'bestdori.com'
}


def readFileContent(fileName: str, asString=False):
    """
    读取文件内容
    :param fileName: 文件名
    :param asString: True时返回字符串，False时返回JSON解析后的对象
    :return: 文件内容
    """
    try:
        f = open(fileName, 'r', encoding='utf-8')
        content = f.read()
    except:
        f = open(fileName, 'r', encoding='ansi')
        content = f.read()
    if not asString:
        content = json.loads(content)
    return content


def writeFile(fileName: str, content):
    """
    写入文件，支持二进制和文本模式
    :param fileName: 文件名
    :param content: 要写入的内容（bytes或str）
    """
    if type(content) is bytes:
        with open(fileName, 'wb') as f:
            f.write(content)
    elif type(content) is str:
        with open(fileName, 'w') as f:
            f.write(content)
    else:
        print(f"The writing failed because got {type(content)} instead of type 'bytes'")


def isExist(filename: str, path):
    """
    检查文件是否存在于指定目录
    :param filename: 文件名
    :param path: 目录路径
    :return: 存在返回True，否则False
    """
    if not os.path.exists(path):
        return False
    return filename in os.listdir(path)


def getDataContentOrText(url: str, maxTryTimes=9, asText=False):
    """
    从URL获取数据，支持重试机制
    :param url: 请求地址
    :param maxTryTimes: 最大重试次数
    :param asText: True时返回文本，False时返回二进制内容
    :return: 获取到的数据，失败返回None
    """
    flag = False
    for i in range(maxTryTimes):
        try:
            print(url)
            d = requests.get(url, timeout=30, headers=headers)
            if asText:
                d = d.text
                if d.find("<!DOCTYPE html>") == -1:
                    flag = True
                else:
                    print(f"The text is wrong, now retrying! This is the try-{i}/{maxTryTimes}")
                    time.sleep(10)
            else:
                d = d.content
                flag = True
        except:
            print(f"Get {url} failed! This is the try-{i}/{maxTryTimes}")
            time.sleep(10)
        if flag:
            break
    if flag:
        return d
    else:
        print(f"Get {url} failed!")
        return None


def infoDownload():
    """下载资源信息文件（包含所有资源的索引）"""
    url = "https://bestdori.com/api/explorer/jp/assets/_info.json"
    info = getDataContentOrText(url)
    writeFile("info_jp.txt", info)


def eventGet():
    """下载活动剧情资源"""
    eventList = readFileContent("info_jp.txt")["scenario"]["eventstory"]
    i = 1
    for event in eventList:
        print(f"{i} / {len(eventList)}")
        # 获取该活动的资源清单JSON
        url = f"https://bestdori.com/api/explorer/jp/assets/scenario/eventstory/{event}.json"
        if isExist(f"{event}.json", "json"):
            fileList = readFileContent(join("json", f"{event}.json"))
        else:
            content = getDataContentOrText(url, asText=True)
            writeFile(join("json", f"{event}.json"), content)
            fileList = json.loads(content)
        # 下载清单中的每个.asset文件
        for file in fileList:
            if file.find(".asset") != -1 and not isExist(file, "活动剧情.asset\\"):
                url = f"https://bestdori.com/assets/jp/scenario/eventstory/{event}_rip/{file}"
                asset = getDataContentOrText(url)
                writeFile("活动剧情.asset\\" + file, asset)
        i += 1


def cardGet():
    cardList = readFileContent("info_jp.txt")["characters"]["resourceset"]
    i = 1
    for card in cardList:
        print(f"{i} / {len(cardList)}")
        url = f"https://bestdori.com/api/explorer/jp/assets/characters/resourceset/{card}.json"
        if isExist(f"{card}.json", "json"):
            fileList = readFileContent(join("json", f"{card}.json"))
        else:
            content = getDataContentOrText(url, asText=True)
            writeFile(join("json", f"{card}.json"), content)
            fileList = json.loads(content)
        for file in fileList:
            if file.find(".asset") != -1 and not isExist(file, "卡牌剧情.asset"):
                url = f"https://bestdori.com/assets/jp/characters/resourceset/{card}_rip/{file}"
                asset = getDataContentOrText(url)
                writeFile(join("卡牌剧情.asset", file), asset)
        i += 1


def mainStoryGet():
    url = "https://bestdori.com/api/explorer/jp/assets/scenario/main.json"
    if isExist("main.json", "json"):
        fileList = readFileContent(join("json", "main.json"))
    else:
        content = getDataContentOrText(url, asText=True)
        writeFile(join("json", "main.json"), content)
        fileList = json.loads(content)
    for file in fileList:
        if file.find(".asset") != -1 and not isExist(file, "主线剧情.asset"):
            url = f"https://bestdori.com/assets/jp/scenario/main_rip/{file}"
            asset = getDataContentOrText(url)
            writeFile(join("主线剧情.asset", file), asset)


def bandStoryGet():
    bandList = readFileContent("info_jp.txt")["scenario"]["band"]
    i = 1
    for band in bandList:
        print(f"{i} / {len(bandList)}")
        url = f"https://bestdori.com/api/explorer/jp/assets/scenario/band/{band}.json"
        if isExist(f"{band}.json", "json"):
            fileList = readFileContent(join("json", f"{band}.json"))
        else:
            content = getDataContentOrText(url, asText=True)
            writeFile(join("json", f"{band}.json"), content)
            fileList = json.loads(content)
        for file in fileList:
            if file.find(".asset") != -1 and not isExist(file, "乐队剧情.asset"):
                url = f"https://bestdori.com/assets/jp/scenario/band/{band}_rip/{file}"
                asset = getDataContentOrText(url)
                writeFile(join("乐队剧情.asset", file), asset)
        i += 1


def areaGet():
    actionSetList = readFileContent("info_jp.txt")["scenario"]["actionset"]
    i = 1
    for actionSet in actionSetList:
        print(f"{i} / {len(actionSetList)}")
        url = f"https://bestdori.com/api/explorer/jp/assets/scenario/actionset/{actionSet}.json"
        if isExist(f"{actionSet}.json", "json"):
            fileList = readFileContent(join("json", f"{actionSet}.json"))
        else:
            content = getDataContentOrText(url, asText=True)
            writeFile(join("json", f"{actionSet}.json"), content)
            fileList = json.loads(content)
        j = 1
        for file in fileList:
            print(f"{j} / {len(fileList)}")
            if file.find(".asset") != -1 and not isExist(file, "场景对话.asset"):
                url = f"https://bestdori.com/assets/jp/scenario/actionset/{actionSet}_rip/{file}"
                asset = getDataContentOrText(url)
                writeFile(join("场景对话.asset", file), asset)
            j += 1
        i += 1


def availableVoicesGet():
    """
    收集所有可用语音文件的URL列表
    遍历info_jp.txt中所有的语音资源，生成voices.txt文件
    该文件记录了每个mp3文件的相对路径，供后续下载使用
    """
    f = open("voices.txt", 'a', encoding='utf-8')
    fileList = readFileContent("info_jp.txt")["sound"]["voice"]["scenario"]
    i = 1
    for file in fileList:
        print(f"{i} / {len(fileList)}")
        if type(fileList[file]) is dict:
            for res in fileList[file]:
                url = f"https://bestdori.com/api/explorer/jp/assets/sound/voice/scenario/{file}/{res}.json"
                if isExist(f"{res}.json", "json"):
                    mp3json = readFileContent(join("json", f"{res}.json"), asString=True)
                else:
                    mp3json = getDataContentOrText(url, asText=True)
                    try:
                        _ = json.loads(mp3json)
                    except:
                        mp3json = "[]"
                writeFile(join("json", f"{res}.json"), mp3json)
                if mp3json is not None:
                    mp3List = json.loads(mp3json)
                    for mp3 in mp3List:
                        if mp3.find(".mp3") != -1:
                            f.write(f"{file}/{res}_rip/{mp3}\n")
        else:
            url = f"https://bestdori.com/api/explorer/jp/assets/sound/voice/scenario/{file}.json"
            if isExist(f"{file}.json", "json"):
                mp3json = readFileContent(join("json", f"{file}.json"), asString=True)
            else:
                mp3json = getDataContentOrText(url, asText=True)
                try:
                    _ = json.loads(mp3json)
                except:
                    mp3json = "[]"
            writeFile(join("json", f"{file}.json"), mp3json)
            if mp3json is not None:
                mp3List = json.loads(mp3json)
                for mp3 in mp3List:
                    if mp3.find(".mp3") != -1:
                        f.write(f"{file}_rip/{mp3}\n")
        i += 1
    f.close()


def fileCheck():
    """
    检查下载的文件是否有效（是否包含HTML错误页）
    删除无效文件，返回是否有错误
    """
    folderNames = ["主线剧情.asset", "乐队剧情.asset", "卡牌剧情.asset", "场景对话.asset", "活动剧情.asset"]
    Error_Flag = False
    for i in range(len(folderNames)):
        dataNames = os.listdir(folderNames[i])
        for name in dataNames:
            filePath = os.path.join(folderNames[i], name)
            if readFileContent(filePath, asString=True).find("<!DOCTYPE html>") != -1:
                Error_Flag = True
                print(f"Error! {filePath}")
                os.remove(filePath)
    return Error_Flag


def allDownload():
    """
    主下载函数
    1. 创建必要的目录
    2. 下载info索引文件
    3. 循环下载所有剧情资源，直到没有错误文件为止
    4. 最后收集语音URL列表
    """
    folderNames = ["主线剧情.asset", "乐队剧情.asset", "卡牌剧情.asset", "场景对话.asset", "活动剧情.asset"]
    for n in folderNames:
        os.makedirs(n, exist_ok=True)
    infoDownload()
    os.makedirs("json", exist_ok=True)
    Done_Flag = False
    while not Done_Flag:
        eventGet()
        cardGet()
        mainStoryGet()
        bandStoryGet()
        areaGet()
        Done_Flag = not fileCheck()
    availableVoicesGet()


if __name__ == "__main__":
    allDownload()
