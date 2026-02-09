import os

def list_directory(path, indent=0):
    items = []
    for item in sorted(os.listdir(path)):
        item_path = os.path.join(path, item)
        prefix = '  ' * indent
        if os.path.isdir(item_path):
            items.append(f"{prefix}- {item}/")
            items.extend(list_directory(item_path, indent + 1))
        else:
            items.append(f"{prefix}- {item}")
    return items

# 查看assets目录结构
assets_path = r"f:\cursor\BD2Script\BD2Script\assets"
print(f"Assets目录结构:")
for item in list_directory(assets_path):
    print(item)

# 查看agent目录结构
agent_path = r"f:\cursor\BD2Script\BD2Script\agent"
print(f"\nAgent目录结构:")
for item in list_directory(agent_path):
    print(item)
