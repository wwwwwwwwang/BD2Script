from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context
import json
import time

from agent.utils.logger import custom_logger as logger
# from utils import LocalStorage

@AgentServer.custom_action("custom_next")
class custom_next(CustomAction):
    """
    自定义next节点
    "custom_action_param": {
            "target_list": ["蘑菇","胡萝卜","小麦"],
            "next_task": "点击确认购买",
            ""
        }
        target_list: 目标物品集合
        pre_task: 前置执行的任务集合（字符串数组） ，必须
        next_task: 完成目标物品集合操作后，执行下一任务节点 ，必须
        1.执行pre_task
        2.遍历target_list并且点击
        4.执行next_task
    """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
        logger.info("进入自定义节点：custom_next")

        argv_dict: dict = json.loads(argv.custom_action_param)
        # argv_dict为空 自定义动作直接结束并视为成功
        if not argv_dict:
            return CustomAction.RunResult(success=True)
        else:
            logger.info(f"自定义参数: {argv_dict}")

        # 获取自定义参数
        target_list = argv_dict.get("target_list", [])
        pre_task = argv_dict.get("pre_task", [])
        next_task = argv_dict.get("next_task", [])
        
        # 参数验证：这三个参数都是必须的
        if not target_list:
            logger.error("参数验证失败：target_list 为空或缺失，该参数必须提供。")
            return CustomAction.RunResult(success=False)
        
        if not pre_task:
            logger.error("参数验证失败：pre_task 为空或缺失，该参数必须提供。")
            return CustomAction.RunResult(success=False)
        
        if not next_task:
            logger.error("参数验证失败：next_task 为空或缺失，该参数必须提供。")
            return CustomAction.RunResult(success=False)
            

        # 点击间隔（秒），用于避免点击过快导致只生效最后一次
        click_interval = float(argv_dict.get("click_interval", 0.6))
        # 任务执行间隔（秒），用于避免任务执行过快
        task_interval = float(argv_dict.get("task_interval", 0.5))
        # 任务执行最大重试次数
        max_retries = int(argv_dict.get("max_retries", 3))

        # 如果pre_task不为空则按顺序执行
        if pre_task:
            logger.info(f"准备执行前置任务: {pre_task}")
            # pre_task 可以是字符串或列表，统一转换为列表处理
            task_list = pre_task if isinstance(pre_task, list) else [pre_task]
            
            for task_name in task_list:
                if not task_name:
                    continue
                
                # 重试逻辑
                task_success = False
                for retry_count in range(max_retries):
                    try:
                        logger.info(f"开始执行前置任务: {task_name} (尝试 {retry_count + 1}/{max_retries})")
                        time.sleep(task_interval)
                        task_result = context.run_task(task_name)
                        time.sleep(task_interval)
                        if task_result is None:
                            logger.warning(f"前置任务 '{task_name}' 执行失败，返回结果为None，准备重试...")
                            continue
                        logger.info(f"前置任务 '{task_name}' 执行完成")
                        task_success = True
                        break
                    except Exception as e:
                        logger.exception(f"执行前置任务 '{task_name}' 出现异常: {e}，准备重试...")
                        if retry_count < max_retries - 1:
                            continue
                
                if not task_success:
                    logger.error(f"前置任务 '{task_name}' 执行失败，已达到最大重试次数 {max_retries} 次")
                    return CustomAction.RunResult(success=False)
        else:
            logger.info("pre_task 为空，跳过前置任务执行")

        
        logger.info("识别当前画面")
        # 截图 获取当前画面
        currentScreen = context.tasker.controller.post_screencap().wait().get()
        logger.info(f"截图获取成功: type={type(currentScreen)}, repr_len={len(str(currentScreen))}")
        # 识别当前画面中的所有元素
        reco_result = context.run_recognition(
            "识别当前画面",
            currentScreen,
            pipeline_override={
                "识别当前画面":{
                    # "roi" : [305,586,862,70],
                            #   "expected":[""],
                              "recognition": "OCR"
                            }
                }
            )
        # 识别结果
        all_results = getattr(reco_result, "all_results", []) or []
        if not all_results:
            logger.warning("识别结果 all_results 为空，后续无匹配操作。")
            return CustomAction.RunResult(success=True)

        # 辅助函数：提取文本与得分（严格匹配，直接比较原文）
        def _get_text(r):
            try:
                if hasattr(r, "text"):
                    return r.text
                if hasattr(r, "label"):
                    return r.label
                if hasattr(r, "detail"):
                    d = r.detail
                    if isinstance(d, str):
                        return d
                    if isinstance(d, dict):
                        return d.get("text") or d.get("name") or str(d)
                if isinstance(r, dict):
                    return r.get("text") or r.get("label") or r.get("detail", "")
                return str(r)
            except Exception:
                return str(r)

        def _get_score(r):
            try:
                return float(getattr(r, "score", None) or (r.get("score") if isinstance(r, dict) else 0.0))
            except Exception:
                return 0.0

        # 对每个目标，严格匹配（text == target），选择分数最高的那个匹配项
        matches_found = False
        for target in target_list:
            best_candidate = None
            best_score = -1.0
            for r in all_results:
                text = (_get_text(r) or "")
                # 严格匹配
                if text == target:
                    score = _get_score(r)
                    if score > best_score:
                        best_score = score
                        best_candidate = r

            if best_candidate is None:
                logger.info(f"目标 '{target}' 未找到任何匹配")
                continue

            matches_found = True
            text = _get_text(best_candidate)
            score = _get_score(best_candidate)
            box = getattr(best_candidate, "box", None) or (best_candidate.get("box") if isinstance(best_candidate, dict) else None)
            logger.info(f"目标 '{target}' 最佳匹配: text={text} score={score} box={box}")

            if not box:
                logger.warning("无 box，跳过点击")
                continue

            # 解析 box -> 中心点并点击
            try:
                if hasattr(box, "x") and hasattr(box, "w"):
                    cx = int(box.x + box.w / 2)
                    cy = int(box.y + box.h / 2)
                elif isinstance(box, (list, tuple)) and len(box) >= 4:
                    cx = int(box[0] + box[2] / 2)
                    cy = int(box[1] + box[3] / 2)
                else:
                    logger.warning(f"box 格式未知: {box}")
                    continue
            except Exception as e:
                logger.exception(f"解析 box 失败: {e}")
                continue

            try:
                click_job = context.tasker.controller.post_click(cx, cy)
                click_job.wait()
                # 等待一段时间，避免连续点击太快导致只有最后一次生效
                time.sleep(click_interval)
                logger.info(f"点击目标 '{target}' 成功: ({cx},{cy})")
            except Exception as e:
                logger.exception(f"点击失败: {e}")

        if not matches_found:
            logger.info("没有匹配到任何目标")

        # 如果next_task不为空则按顺序执行
        if next_task:
            logger.info(f"准备执行后置任务: {next_task}")
            # next_task 可以是字符串或列表，统一转换为列表处理
            task_list = next_task if isinstance(next_task, list) else [next_task]
            
            for task_name in task_list:
                if not task_name:
                    continue
                
                # 重试逻辑
                task_success = False
                for retry_count in range(max_retries):
                    try:
                        logger.info(f"开始执行后置任务: {task_name} (尝试 {retry_count + 1}/{max_retries})")
                        time.sleep(task_interval)
                        task_result = context.run_task(task_name)
                        time.sleep(task_interval)
                        if task_result is None:
                            logger.warning(f"后置任务 '{task_name}' 执行失败，返回结果为None，准备重试...")
                            continue
                        logger.info(f"后置任务 '{task_name}' 执行完成")
                        task_success = True
                        break
                    except Exception as e:
                        logger.exception(f"执行后置任务 '{task_name}' 出现异常: {e}，准备重试...")
                        if retry_count < max_retries - 1:
                            continue
                
                if not task_success:
                    logger.error(f"后置任务 '{task_name}' 执行失败，已达到最大重试次数 {max_retries} 次")
                    return CustomAction.RunResult(success=False)
        else:
            logger.info("next_task 为空，跳过后置任务执行")

        logger.info("custom_next 处理完成，准备返回。")
        return CustomAction.RunResult(success=True)