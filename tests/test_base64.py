import requests
import base64

# 读取图片并转换为base64
with open("test7.png", "rb") as f:
    image_b64 = base64.b64encode(f.read()).decode()

# 使用新接口格式
data = {
    "image": image_b64,
    "task_name": "belt_foreign_object",  # 从 config.yaml 中选择任务
}

response = requests.post("http://36.7.84.146:23576/api/v1/verify", json=data)

print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")
print()

result = response.json()
if result.get("match"):
    print("继续post到平台")
else:
    print("跳过")

print(f"Match: {result['match']}")
print(f"Reason: {result['reason']}")
print(f"Processing time: {result['processing_time']}s")

# 可用的 task_name:
# - personnel_fence: 人员围栏检测
# - belt_foreign_object: 皮带异物检测
# - crowd_detection: 人员拥挤检测
# - sleep_on_duty: 睡岗检测
# - safety_belt: 安全带检测
# - belt_deviation: 皮带跑偏检测
