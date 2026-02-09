from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context
from maa.define import BoxAndCountResult
from agent.utils.logger import custom_logger as logger
import time


@AgentServer.custom_action("custom_fishing1")
class custom_fishing(CustomAction):
    """
        运行自定义捕鱼动作。

        逻辑说明：
        外层循环（处理弱点）：
            截取当前屏幕图像，
                并调用识别器“检查黄色块数量”获取弱点区域黄色块的数量。
                如果获取到的黄色块数量为0，认为没有进入弱点命中节点
                    调用 “检测是否上鱼” 识别器
                        如果识别到上鱼，认为上鱼成功，执行点击，return CustomAction.RunResult(success=True);
                        如果未识别到上鱼，认为没有上鱼，return CustomAction.RunResult(success=False);
                内层循环（处理指针移动，判断是否进入黄色弱点区域）：
                    循环截图判断弱点区域黄色块数量是否减少
                        如果减少，认为指针进入黄色弱点区域，触发点击，结束内层循环开始下一轮外层循环获取新的弱点区域进行判断。
                        如果未减少，认为指针未进入黄色弱点区域，继续循环判断。
        参数：
        - context: 当前任务上下文，包含 tasker、controller、识别接口等
        - argv: 运行参数（本动作未使用）

        返回：CustomAction.RunResult(success=True)
        """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg
    ) -> CustomAction.RunResult:
        logger.info("捕鱼动作开始")
        logger.info(f"运行参数: {argv}")
        # 外层循环（处理弱点）
        while True:
            # 初始弱点区域黄色块数量
            initial_yellow_count = 0
            # 当前画面弱点区域黄色块数量
            curr_yellow_count = 0

            # 截取当前屏幕图像找到弱点黄色区域
            initial_image = context.tasker.controller.post_screencap().wait().get()
            # 调用识别器“检查黄色块数量”获取弱点区域黄色块的数量
            check_yellow_block_result = context.run_recognition("检查黄色块数量", initial_image)

            # 判断对象是否为空
            if (
                check_yellow_block_result
                and check_yellow_block_result.hit
                and check_yellow_block_result.best_result
                and isinstance(check_yellow_block_result.best_result, BoxAndCountResult)
            ):
                initial_yellow_count = check_yellow_block_result.best_result.count
                curr_yellow_count = check_yellow_block_result.best_result.count
                logger.info(f"弱点黄色块数量: {initial_yellow_count}")
            
            while True:
                # 截取当前屏幕图像找到弱点黄色区域
                image = context.tasker.controller.post_screencap().wait().get()
                # 调用识别器“检查黄色块数量”获取弱点区域黄色块的数量
                check_yellow_block_result = context.run_recognition("检查黄色块数量", image)

        