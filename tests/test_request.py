import requests

files = {"image": open("test7.png", "rb")}
data = {
    "task_description": "首先检测画面中是否存在人员。若未发现人员或图像模糊不可辨认，直接判定为不违章。若发现任何人员，请立即寻找图像中是否有明确完整的围栏或栅栏结构。判定标准如下：只有当‘清晰可见围栏’且‘人员明确位于围栏外部’这两个条件同时满足时，才可豁免为不违章。除此之外的所有包含人员的情况——特别是‘人员在围栏内部’，以及‘有人员但未发现任何围栏‘，均必须判定为违章。",
}
data1 = {
    "task_description": "请聚焦于传送带表面的煤流区域，进行异物及较大块煤检测。请仔细搜索画面中是否存在‘尺寸较大’的物体。判定标准如下：如果画面中出现任何体积明显大于周围平均煤炭颗粒度的物体，且该物体在细碎的煤流中显得突兀、不协调，请直接判定为违章。反之，如果传送带上的煤流整体颗粒度均匀，没有发现明显突出的较大单独个体，则判定为不违章。",
}
response = requests.post(
    "http://36.7.84.146:23576/api/v1/verify", files=files, data=data1
)

result = response.json()
if result["match"]:
    print("继续post到平台")

else:
    print("跳过")

print(f"Match: {result['match']}")
print(f"Reason: {result['reason']}")
print(f"Processing time: {result['processing_time']}s")

# 安全带（没有框）
# 皮带异物 （没有模型）
# 睡岗 （没有框）
# 皮带跑偏 （图片带有电子围栏）

# 图片全部使用base64
