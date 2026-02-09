"""
单一职责的商品点击 Custom Action

仅负责：
1. 截图并执行 OCR 识别
2. 遍历目标物品列表并点击匹配项
3. 返回成功/失败结果

任务流转交给 Pipeline 的 next 字段控制
"""

from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context
import json

from agent.utils.logger import custom_logger as logger


@AgentServer.custom_action("click_items")
class ClickItems(CustomAction):
    """
    OCR 识别并点击目标物品列表

    Pipeline 配置示例：
    {
        "action": "Custom",
        "custom_action": "click_items",
        "custom_action_param": {
            "target_list": ["蘑菇", "胡萝卜", "小麦"],
            "click_interval": 0.5,
            "strict_match": true
        }
    }

    参数说明：
    - target_list: 目标物品名称列表（必须）
    - click_interval: 点击间隔秒数（可选，默认 0.5）
    - strict_match: 是否严格匹配文本（可选，默认 true）
    - roi: OCR 识别区域 [x, y, w, h]（可选，默认全屏）
    """

    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
        logger.info("进入自定义节点：click_items")

        # 解析参数
        try:
            params = (
                json.loads(argv.custom_action_param) if argv.custom_action_param else {}
            )
        except json.JSONDecodeError as e:
            logger.error(f"参数解析失败: {e}")
            return CustomAction.RunResult(success=False)

        # 参数为空时直接返回成功
        if not params:
            logger.info("参数为空，跳过执行")
            return CustomAction.RunResult(success=True)

        logger.info(f"自定义参数: {params}")

        # 获取参数
        target_list = params.get("target_list", [])
        click_interval = float(params.get("click_interval", 0.5))
        strict_match = params.get("strict_match", True)
        roi = params.get("roi", None)

        # 验证必须参数
        if not target_list:
            logger.warning("target_list 为空，跳过执行")
            return CustomAction.RunResult(success=True)

        logger.info(f"目标物品列表: {target_list}")

        # 截图
        logger.info("正在截图...")
        image = context.tasker.controller.post_screencap().wait().get()
        if image is None:
            logger.error("截图失败")
            return CustomAction.RunResult(success=False)

        # 构建 OCR 识别配置
        ocr_config = {"recognition": "OCR"}
        if roi:
            ocr_config["roi"] = roi

        # 执行 OCR 识别
        logger.info("正在执行 OCR 识别...")
        reco_result = context.run_recognition(
            "OCR识别商品", image, pipeline_override={"OCR识别商品": ocr_config}
        )

        # 获取识别结果
        all_results = getattr(reco_result, "all_results", []) or []
        if not all_results:
            logger.warning("OCR 识别结果为空")
            return CustomAction.RunResult(success=True)

        logger.info(f"识别到 {len(all_results)} 个文本区域")

        # 点击匹配的物品
        clicked_count = 0
        for target in target_list:
            best_match = self._find_best_match(all_results, target, strict_match)

            if best_match is None:
                logger.info(f"目标 '{target}' 未找到匹配")
                continue

            # 获取点击坐标
            click_pos = self._get_click_position(best_match)
            if click_pos is None:
                logger.warning(f"目标 '{target}' 无法获取点击坐标")
                continue

            cx, cy = click_pos
            logger.info(f"点击目标 '{target}': ({cx}, {cy})")

            # 执行点击
            try:
                context.tasker.controller.post_click(cx, cy).wait()
                clicked_count += 1

                # 点击间隔（使用框架的 post_delay 更好，但这里为了兼容性保留）
                if click_interval > 0 and target != target_list[-1]:
                    import time

                    time.sleep(click_interval)

            except Exception as e:
                logger.exception(f"点击失败: {e}")

        logger.info(
            f"click_items 完成，成功点击 {clicked_count}/{len(target_list)} 个目标"
        )
        return CustomAction.RunResult(success=True)

    def _find_best_match(self, results, target: str, strict: bool):
        """查找最佳匹配的识别结果"""
        best_candidate = None
        best_score = -1.0

        for r in results:
            text = self._get_text(r)
            if text is None:
                continue

            # 匹配判断
            if strict:
                matched = text == target
            else:
                matched = target in text

            if matched:
                score = self._get_score(r)
                if score > best_score:
                    best_score = score
                    best_candidate = r

        return best_candidate

    def _get_text(self, result) -> str:
        """从识别结果中提取文本"""
        try:
            if hasattr(result, "text"):
                return result.text
            if hasattr(result, "label"):
                return result.label
            if hasattr(result, "detail"):
                detail = result.detail
                if isinstance(detail, str):
                    return detail
                if isinstance(detail, dict):
                    return detail.get("text") or detail.get("name") or str(detail)
            if isinstance(result, dict):
                return (
                    result.get("text")
                    or result.get("label")
                    or result.get("detail", "")
                )
            return str(result)
        except Exception:
            return None

    def _get_score(self, result) -> float:
        """从识别结果中提取置信度分数"""
        try:
            if hasattr(result, "score"):
                return float(result.score) if result.score is not None else 0.0
            if isinstance(result, dict):
                return float(result.get("score", 0.0))
            return 0.0
        except Exception:
            return 0.0

    def _get_click_position(self, result) -> tuple:
        """从识别结果中提取点击坐标（中心点）"""
        try:
            box = getattr(result, "box", None)
            if box is None and isinstance(result, dict):
                box = result.get("box")

            if box is None:
                return None

            # box 可能是 Rect 对象或 [x, y, w, h] 列表
            if hasattr(box, "x") and hasattr(box, "w"):
                cx = int(box.x + box.w / 2)
                cy = int(box.y + box.h / 2)
            elif isinstance(box, (list, tuple)) and len(box) >= 4:
                cx = int(box[0] + box[2] / 2)
                cy = int(box[1] + box[3] / 2)
            else:
                return None

            return (cx, cy)
        except Exception:
            return None
