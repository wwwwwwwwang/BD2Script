from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context
from maa.define import ColorMatchResult, BoxAndCountResult, Rect
from agent.utils.logger import custom_logger as logger
import time
import json


@AgentServer.custom_action("custom_fishing")
class custom_fishing(CustomAction):
    """
        运行自定义捕鱼动作。

        逻辑说明：
        1. 截取当前屏幕图像并调用识别器“检查黄色块数量”获取黄色块的数量。
        2. 记录弱点的黄色块数量（如果识别成功）。
        3. 在最多2秒的时间窗口内重复截图并识别：
           - 如果当前黄色块数量比弱点数量减少超过50，认为发生了显著变化，跳出等待。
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
        # logger.info(f"运行参数: {argv}")
        argv_dict: dict = json.loads(argv.custom_action_param)
        # argv_dict为空 自定义动作直接结束并视为成功
        if argv_dict:
            logger.info(f"自定义参数: {argv_dict}")
        # 最大循环次数
        max_loops = argv_dict.get("max_loops", 10)
        # 当前循环次数
        curr_loop_idx = 0
        # 进入一个无限循环，弱点可能需要多次命中才能上鱼
        while True:
            curr_loop_idx += 1
            logger.info(f"第 {curr_loop_idx} 次循环开始")
            # 当 max_loops 为 0 时表示无限制，只有在 max_loops > 0 时才进行次数限制判断
            if max_loops > 0 and curr_loop_idx > max_loops:
                logger.info("循环次数超过最大限制，返回失败")
                return CustomAction.RunResult(success=False)
            # 截图并识别弱点黄色块数量（同步等待截图完成）
            logger.info("发送弱点截屏请求")
            image = context.tasker.controller.post_screencap().wait().get()
            logger.info("收到弱点截屏，调用识别器 '检查黄色块数量'")
            # 获取识别接口检测结果
            result = context.run_recognition("检查黄色块数量", image)

            # 重写的检测参数
            pipeline_override = {}

            # 如果识别成功且 best_result 是 BoxAndCountResult，则读取计数值
            if (
                result
                and result.hit
                and result.best_result
                and isinstance(result.best_result, BoxAndCountResult)
            ):
                logger.info(f"找到黄色弱点区域，result.hit：{result.hit}，result.best_result：{result.best_result}，isinstance(result.best_result, BoxAndCountResult)：{isinstance(result.best_result, BoxAndCountResult)}")
                # 打印一下 result.best_result.box
                logger.info(f"弱点区域: {result.best_result.box}")
                if isinstance(result.best_result.box, Rect):
                    pipeline_override = {
                        "recognition": {
                            "type": "ColorMatch",
                            "param": {
                                "roi": [result.best_result.box.x,result.best_result.box.y,result.best_result.box.w,result.best_result.box.h],
                                "connected": True,
                                "method":6,
                                "upper": [254],
                                "lower": [200]
                            }
                        }
                    }
                    # 在一个最多持续 2 秒的短循环里，反复截图并检查数量变化
                    start_time = time.time()
                    loop_idx = 0
                    while time.time() - start_time < 2:
                        loop_idx += 1
                        elapsed = time.time() - start_time
                        logger.info(f"第 {loop_idx} 次循环开始, 已用时={elapsed:.3f}s")
                        # 弱点区域的截图 没有找到亮块 重新截图获取当前页面
                        bright_spot_image = context.tasker.controller.post_screencap().wait().get()
                        # 调用识别节点 检查亮块数量的识别结果
                        bright_spot_result = context.run_recognition("检查亮块数量", bright_spot_image, pipeline_override)
                        if (
                            bright_spot_result
                            and bright_spot_result.hit
                            and bright_spot_result.best_result
                            and isinstance(bright_spot_result.best_result, BoxAndCountResult)
                        ):
                            logger.info(f"从弱点黄色区域寻找亮块命中，bright_spot_result.hit：{bright_spot_result.hit}，bright_spot_result.best_result：{bright_spot_result.best_result}，isinstance(bright_spot_result.best_result, BoxAndCountResult)：{isinstance(bright_spot_result.best_result, BoxAndCountResult)}")
                            # 拿到弱点区域亮块数量
                            bright_spot_count = bright_spot_result.best_result.count
                            # 打印弱点区域亮块数量
                            logger.info(f"检测到弱点区域亮块{bright_spot_count}")
                            if(bright_spot_count>0):
                                # 指针经过弱点区域 触发点击
                                logger.info("发送点击 (1171, 618)")
                                context.tasker.controller.post_click(1171, 618).wait()
                                logger.info("点击已发送，捕鱼动作结束")
                                # 本次弱点区域已经命中完成，跳出本次循环，执行下一次循环
                                continue
                else:
                    # 找到黄色区域，但result.best_result.box不是Rect类型
                    logger.info(f"找到黄色区域，但result.best_result.box不是Rect类型: {result.best_result.box}")
                    # 如果识别没有命中(截图中没有出现弱点的黄色区域)，则执行任务 "检测是否上鱼" 判断是否已经上鱼
                    if result is None or not result.hit:
                        logger.info(f"识别未命中，执行任务 '检测是否上鱼'")
                        # 执行任务，框架会自动处理识别和点击action
                        task_result = context.run_task("检测是否上鱼")
                        if task_result:
                            logger.info("检测到上鱼，任务已执行点击，捕鱼动作结束")
                            return CustomAction.RunResult(success=True)    
                        else:
                            logger.info("未检测到上鱼，继续循环")
                            break
                    # 跳出本次循环，执行下一次循环
                    continue
            else:
                # 如果识别没有命中(截图中没有出现弱点的黄色区域)，则执行任务 "检测是否上鱼" 判断是否已经上鱼
                if result is None or not result.hit:
                    logger.info(f"识别未命中，执行任务 '检测是否上鱼'")
                    # 执行任务，框架会自动处理识别和点击action
                    task_result = context.run_task("检测是否上鱼")
                    if task_result:
                        logger.info("检测到上鱼，任务已执行点击，捕鱼动作结束")
                        return CustomAction.RunResult(success=True)    
                    else:
                        logger.info("未检测到上鱼，继续循环")
                        continue    
        