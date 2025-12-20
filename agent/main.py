import sys

from maa.agent.agent_server import AgentServer
from maa.toolkit import Toolkit

import agent.custom.action.custom_next
# import my_reco


def main():
    Toolkit.init_option("./")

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
