import sys
import inspect

from maa.agent.agent_server import AgentServer
from maa.toolkit import Toolkit

import agent.custom.action
import agent.custom.action.custom_next
import agent.custom.action.custom_fishing
import agent.custom.action.click_items  # 新增：单一职责的商品点击 Action
import agent.custom.action.purchase_manager  # 新增：集中式采购管理器

# import my_reco


def main():
    Toolkit.init_option("./")

    # 打印 agent.custom.action 包下的对象
    print("=" * 60)
    print("导入的 agent.custom.action 包下的对象:")
    print("=" * 60)

    # 获取包下的所有成员
    members = inspect.getmembers(agent.custom.action)
    for name, obj in members:
        if not name.startswith("_"):  # 跳过私有属性
            obj_type = type(obj).__name__
            if inspect.ismodule(obj):
                print(f"  - {name}: <module>")
            elif inspect.isclass(obj):
                print(f"  - {name}: <class {obj.__name__}>")
            else:
                print(f"  - {name}: <{obj_type}>")

    print("=" * 60)

    if len(sys.argv) < 2:
        print("用法：python main.py <socket_id>")
        print("socket_id 由 AgentIdentifier 提供。")
        sys.exit(1)

    socket_id = sys.argv[-1]

    AgentServer.start_up(socket_id)
    AgentServer.join()
    AgentServer.shut_down()


if __name__ == "__main__":
    main()
