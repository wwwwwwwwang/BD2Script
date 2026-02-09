from maa.agent.agent_server import AgentServer
from maa.custom_action import CustomAction
from maa.context import Context
import json
import time
from agent.utils.logger import custom_logger as logger


@AgentServer.custom_action("purchase_manager")
class PurchaseManager(CustomAction):
    """
    集中式采购管理器
    遍历配置的卡带（商店），检查物品状态并执行购买。
    """

    def run(
        self, context: Context, argv: CustomAction.RunArg
    ) -> CustomAction.RunResult:
        logger.info("开始执行采购管理器...")

        # 配置：定义卡带、入口任务和目标物品
        TAPE_CONFIG = [
            {
                "name": "血骑士",
                "entry_task": "血骑士_进入商店",
                "items": ["蘑菇", "胡萝卜", "小麦", "米", "甜辣酱"],
            },
            {
                "name": "苍蓝魔女",
                "entry_task": "苍蓝魔女_进入商店",
                "items": ["大麦", "黄油", "啤酒花", "牛奶", "白糖", "小麦", "鸡蛋"],
            },
            {
                "name": "迷雾神射手",
                "entry_task": "迷雾神射手_进入商店",
                "items": ["苹果", "葡萄", "蜂蜜", "白糖", "黄油"],
            },
            {
                "name": "恩德与猫",
                "entry_task": "恩德与猫_进入商店",
                "items": ["咖啡豆", "三文鱼", "牛奶", "香草", "米", "小麦"],
            },
            {
                "name": "沙漠之花",
                "entry_task": "沙漠之花_进入商店",
                "items": ["哈密瓜", "白糖", "藏红花"],
            },
            {
                "name": "异教徒",
                "entry_task": "异教徒_进入商店",
                "items": ["洋葱", "米", "甜椒", "奶酪", "鸡蛋", "小麦"],
            },
            {
                "name": "叛逆天使",
                "entry_task": "叛逆天使_进入商店",
                "items": ["三文鱼", "小麦", "番茄", "芥末", "米", "奶酪", "萝卜缨"],
            },
            {
                "name": "真之狂想曲",
                "entry_task": "真之狂想曲_进入商店",
                "items": ["玉米", "豆子", "奶酪", "小麦", "料酒"],
            },
            {
                "name": "铁处女",
                "entry_task": "铁处女_进入商店",
                "items": ["杏仁", "黄油", "白糖"],
            },
            {
                "name": "霍尔蒙克斯",
                "entry_task": "霍尔蒙克斯_进入商店",
                "items": ["杏仁", "黄油", "白糖"],
            },
            {
                "name": "虚数游戏",
                "entry_task": "虚数游戏_进入商店",
                "items": [
                    "洋葱",
                    "米",
                    "甜椒",
                    "奶酪",
                    "香草",
                    "鸡蛋",
                    "小麦",
                    "橄榄油",
                ],
            },
            {
                "name": "黑羽毛",
                "entry_task": "黑羽毛_进入商店",
                "items": ["咖啡豆", "三文鱼", "牛奶", "香草", "米", "小麦"],
            },
            {
                "name": "雪之歌",
                "entry_task": "雪之歌_进入商店",
                "items": ["苹果", "葡萄", "蜂蜜", "白糖", "黄油"],
            },
            {
                "name": "神圣审判",
                "entry_task": "神圣审判_进入商店",
                "items": ["杏仁", "黄油", "白糖"],
            },
            {
                "name": "变质的誓言",
                "entry_task": "变质的誓言_进入商店",
                "items": ["胡萝卜", "苹果", "香草", "洋葱", "番茄", "芥末"],
            },
            {
                "name": "三国同盟",
                "entry_task": "三国同盟_进入商店",
                "items": ["三文鱼", "盐", "料酒", "奶酪", "咖啡豆", "白糖"],
            },
            {
                "name": "试炼之路",
                "entry_task": "试炼之路_进入商店",
                "items": ["杏仁", "啤酒花", "盐", "白糖", "小麦", "米"],
            },
            {
                "name": "救赎",
                "entry_task": "救赎_进入商店",
                "items": ["玉米", "苹果", "鸡蛋", "小麦", "米", "大麦", "牛奶"],
            },
            {
                "name": "被遗忘的战争",
                "entry_task": "被遗忘的战争_进入商店",
                "items": ["盐", "咖啡豆", "黄油", "白糖", "奶酪", "香草"],
            },
            {
                "name": "火种",
                "entry_task": "火种_进入商店",
                "items": ["水果罐头", "辣椒", "白糖", "巧克力", "辣椒素", "牛奶"],
            },
            {
                "name": "无尽噩梦",
                "entry_task": "无尽噩梦_进入商店",
                "items": [
                    "巧克力",
                    "鱼子酱罐头",
                    "白糖",
                    "牛奶",
                    "鸡蛋",
                    "黄油",
                    "奶酪",
                ],
            },
            {
                "name": "大游戏",
                "entry_task": "大游戏_进入商店",
                "items": [
                    "米",
                    "袋装鸡胸肉",
                    "调味海苔",
                    "甜椒",
                    "辣椒",
                    "蛋黄酱",
                    "小麦",
                    "辣椒素",
                ],
            },
            {
                "name": "碧游宫",
                "entry_task": "碧游宫_进入商店",
                "items": ["苹果", "葡萄", "蜂蜜", "白糖", "黄油"],
            },
            {
                "name": "独行者",
                "entry_task": "独行者_进入商店",
                "items": ["苹果", "葡萄", "蜂蜜", "白糖", "黄油"],
            },
            {
                "name": "合约之结",
                "entry_task": "合约之结_进入商店",
                "items": ["巧克力", "金枪鱼罐头", "吐司", "牛奶", "黄油", "鸡蛋"],
            },
            {
                "name": "夏日骑士",
                "entry_task": "夏日骑士_进入商店",
                "items": ["巧克力", "金枪鱼罐头", "吐司", "牛奶", "黄油", "鸡蛋"],
            },
            {
                "name": "噩梦之冬",
                "entry_task": "噩梦之冬_进入商店",
                "items": ["水果罐头", "辣椒", "白糖", "巧克力", "辣椒素", "牛奶"],
            },
            {
                "name": "海滨天使",
                "entry_task": "海滨天使_进入商店",
                "items": [
                    "巧克力",
                    "鱼子酱罐头",
                    "白糖",
                    "牛奶",
                    "鸡蛋",
                    "黄油",
                    "奶酪",
                ],
            },
            {
                "name": "记忆边境",
                "entry_task": "记忆边境_进入商店",
                "items": ["水果罐头", "辣椒", "白糖", "巧克力", "辣椒素", "牛奶"],
            },
        ]

        # 通用任务
        TASK_CLICK_CONFIRM_BUY = "点击确认购买"
        TASK_CONFIRM_BUY = "确认购买"

        for tape in TAPE_CONFIG:
            logger.info(f"========== 处理卡带: {tape['name']} ==========")

            # 1. 进入商店
            if not self._run_task_check(context, tape["entry_task"]):
                logger.error(f"进入商店 {tape['name']} 失败。跳过该卡带。")
                continue

            # 2. 处理物品
            # 策略：扫描 -> 识别目标 -> 检查是否已购买 -> 购买 -> 重复/下一个
            self._process_shop_items(
                context, tape["items"], TASK_CLICK_CONFIRM_BUY, TASK_CONFIRM_BUY
            )

            # 3. 过渡
            # 隐式过渡：一旦物品处理完毕，即结束该卡带逻辑。
            # 下一次迭代将调用下一个卡带的 `entry_task` 进行导航。
            # 如果需要显式的“退出商店”，应在此处添加。
            # 假设“入口任务”处理了“退出上一个+进入新商店”或“从地图进入”。

            logger.info(f"卡带处理完成: {tape['name']}")
            time.sleep(1)

        logger.info("所有卡带处理完毕。采购任务完成。")
        return CustomAction.RunResult(success=True)

    def _run_task_check(
        self, context: Context, task_name: str, wait_time: float = 2.0
    ) -> bool:
        """执行任务并等待。如果成功则返回 True（简单检查）。"""
        logger.info(f"执行任务: {task_name}")
        try:
            context.run_task(task_name)
            time.sleep(wait_time)
            return True
        except Exception as e:
            logger.error(f"运行任务 {task_name} 时出错: {e}")
            return False

    def _process_shop_items(
        self,
        context: Context,
        target_items: list,
        confirm_task1: str,
        confirm_task2: str,
    ):
        """扫描物品，若未售罄则购买。"""
        logger.info(f"当前商店目标物品: {target_items}")

        # 扫描重试逻辑
        max_retries = 3
        for attempt in range(max_retries):
            # 1. 截图与识别
            logger.info(f"扫描商店物品 (尝试 {attempt + 1}/{max_retries})...")

            # 使用通用 OCR 流水线进行 context.run_recognition
            # 注意：我们要么依赖现有的 'OCR' 流水线，要么创建一个临时的。
            screencap = context.tasker.controller.post_screencap().wait().get()
            if screencap is None:
                logger.warning("获取截图失败。")
                continue

            # 临时 OCR 流水线
            rec_result = context.run_recognition(
                "Custom_OCR",
                screencap,
                pipeline_override={
                    "Custom_OCR": {
                        "recognition": "OCR",
                        "expected": target_items,  # 优化：查找特定物品
                        "roi": [0, 0, 1280, 720],  # 全屏或按需调整
                    }
                },
            )

            results = getattr(rec_result, "all_results", []) or []
            if not results:
                logger.info("未在屏幕上检测到目标物品。")
                # 可能需要滚动？或者商店为空/加载失败。
                # 目前假设若未发现任何内容，可能已完成或需要重试。
                if attempt < max_retries - 1:
                    time.sleep(1)
                    continue
                else:
                    break

            # 2. 筛选与购买
            items_bought_count = 0

            # 将结果映射到物品
            # 结构：{ "物品名": [结果对象, ...] }
            # 我们想处理它们。

            for item in target_items:
                # 查找此物品的最佳匹配
                match = self._find_best_match(results, item)
                if not match:
                    continue

                logger.info(f"找到物品: {item}。正在检查状态...")

                # TODO: 检查“售罄”状态。
                # 由于没有模板，我们直接尝试购买。
                # 如果购买流程失败（例如确认弹窗未出现），则假设已购买/不可用。

                success = self._buy_item(context, match, confirm_task1, confirm_task2)
                if success:
                    items_bought_count += 1
                    logger.info(f"成功购买 {item}")
                else:
                    logger.warning(f"购买 {item} 失败（可能已售罄或点击失败）。")

            # 如果购买了物品，可能需要重新扫描，因为界面可能会验证状态或移位。
            # 如果未购买任何物品（全部失败或未找到），则结束此视图的处理。
            if items_bought_count > 0:
                logger.info(
                    f"购买了 {items_bought_count} 个物品。正在重新扫描以确保安全..."
                )
                time.sleep(1)
                continue  # 重新扫描循环
            else:
                logger.info("在本次扫描中未发现可购买物品。商店处理完成。")
                break

    def _find_best_match(self, results, target_text):
        """查找与目标文本匹配度最高的结果。"""
        candidates = []
        for r in results:
            text = self._get_text(r)
            if target_text in text:  # 宽松匹配还是精确匹配？
                candidates.append(r)

        if not candidates:
            return None

        # 返回最佳分数
        return max(candidates, key=lambda x: self._get_score(x))

    def _buy_item(self, context: Context, match, task1: str, task2: str) -> bool:
        """点击物品 -> 确认购买逻辑。"""

        # 1. 点击物品
        self._click_match(context, match)
        time.sleep(0.5)

        # 2. 点击“点击确认购买”（模板匹配任务）
        # 我们尝试运行该任务。逻辑：如果按钮出现，则点击它。
        # 如果未出现（run_task 失败或未找到），则假设物品已售罄。

        logger.info(f"尝试第一次确认: {task1}")
        # 注意：如果识别失败，context.run_task 可能会返回 None。
        # 我们需要捕获它。

        # 检查“确认”按钮是否出现
        # 我们可以尝试执行该任务。
        task_res = context.run_task(task1)

        # 如果 task_res 有效（找到），则进行第二次确认。
        # 如果 task_res 为 None/False，则“确认”弹窗可能未弹出 -> 物品已售罄。
        if not task_res or (hasattr(task_res, "success") and not task_res.success):
            logger.info("确认弹窗未出现。物品可能已售罄。")
            return False

        time.sleep(0.3)

        # 3. 点击“确认购买”（OCR '确认'）
        logger.info(f"尝试最终确认: {task2}")
        context.run_task(task2)

        return True

    def _get_text(self, r):
        # 安全提取文本的辅助函数
        if hasattr(r, "text"):
            return r.text
        if isinstance(r, dict):
            return r.get("text", "")
        return str(r)

    def _get_score(self, r):
        if hasattr(r, "score"):
            return float(r.score)
        if isinstance(r, dict):
            return float(r.get("score", 0.0))
        return 0.0

    def _click_match(self, context, match):
        box = getattr(match, "box", None) or (
            match.get("box") if isinstance(match, dict) else None
        )
        if not box:
            return

        if hasattr(box, "x"):
            cx, cy = int(box.x + box.w / 2), int(box.y + box.h / 2)
        elif isinstance(box, (list, tuple)) and len(box) >= 4:
            cx, cy = int(box[0] + box[2] / 2), int(box[1] + box[3] / 2)
        else:
            return

        context.tasker.controller.post_click(cx, cy).wait()
