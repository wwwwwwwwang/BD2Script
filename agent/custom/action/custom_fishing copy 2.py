from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context
from maa.define import ColorMatchResult, BoxAndCountResult
from agent.utils.logger import custom_logger as logger
import time


@AgentServer.custom_action("custom_fishing")
class custom_fishing(CustomAction):
    """
        运行自定义捕鱼动作。

        逻辑说明：
        1. 截取当前屏幕图像并调用识别器“检查黄色块数量”获取黄色块的数量。
        2. 记录初始的黄色块数量（如果识别成功）。
        3. 在最多2秒的时间窗口内重复截图并识别：
           - 如果当前黄色块数量比初始数量减少超过50，认为发生了显著变化，跳出等待。
           - 如果识别未命中（result 为 None 或 result.hit 为 False），认为无需继续等待，直接返回成功。
        4. 最终执行一次点击操作（坐标 (1171, 618)），并返回成功结果。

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
        logger.debug("运行参数: %s", argv)

        # 第一次截图并识别黄色块数量（同步等待截图完成）
        logger.debug("发送初始截屏请求")
        image = context.tasker.controller.post_screencap().wait().get()
        logger.debug("收到初始截屏，调用识别器 '检查黄色块数量'")
        result = context.run_recognition("检查黄色块数量", image)

        # 初始和当前黄色块计数
        initial_yellow_count = 0
        yellow_count = 0

        # 如果识别成功且 best_result 是 BoxAndCountResult，则读取计数值
        if not result:
            logger.debug("初始图像识别返回 None")
        else:
            logger.debug("识别结果: hit=%s, best_result=%s", getattr(result, "hit", None), type(getattr(result, "best_result", None)).__name__)

        if (
            result
            and result.hit
            and result.best_result
            and isinstance(result.best_result, BoxAndCountResult)
        ):
            initial_yellow_count = result.best_result.count
            yellow_count = result.best_result.count
            logger.info("初始黄色块数量: %d", initial_yellow_count)

        # 在一个最多持续 2 秒的短循环里，反复截图并检查数量变化
        start_time = time.time()
        loop_idx = 0
        while time.time() - start_time < 2:
            loop_idx += 1
            elapsed = time.time() - start_time
            logger.debug("第 %d 次循环开始, 已用时=%.3fs, 当前=%d, 初始=%d", loop_idx, elapsed, yellow_count, initial_yellow_count)

            # 若当前数量比初始数量减少超过阈值（50），认为状态发生明显变化，提前退出等待
            if yellow_count < initial_yellow_count - 50:
                logger.info("黄色块数量显著减少: %d -> %d，退出循环", initial_yellow_count, yellow_count)
                break

            # 否则继续抓取最新画面并重新识别
            logger.debug("循环 %d 中发送截屏请求", loop_idx)
            image = context.tasker.controller.post_screencap().wait().get()
            logger.debug("循环 %d 中收到截屏，调用识别", loop_idx)
            result = context.run_recognition("检查黄色块数量", image)

            # 如果识别没有命中，说明没有需要等待的后续事件，直接返回成功
            if result is None or not result.hit:
                logger.info("循环 %d 中识别未命中 (result=%s)，返回成功", loop_idx, result)
                return CustomAction.RunResult(success=True)

            # 更新当前黄色块数量（确保类型正确）
            if result.best_result and isinstance(result.best_result, BoxAndCountResult):
                old = yellow_count
                yellow_count = result.best_result.count
                logger.debug("黄色数量更新: %d -> %d", old, yellow_count)

        # 循环结束后执行一次点击动作（坐标由原逻辑指定）
        logger.info("发送点击 (1092,595)")
        context.tasker.controller.post_click(1092,595).wait()
        logger.info("点击已发送，HIT结束")

        # 返回成功，表示该自定义动作完成
        return CustomAction.RunResult(success=True)