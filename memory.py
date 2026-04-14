import re


class MemoryStore:
    def __init__(self):
        self.profile = {
            "name": None,
            "likes": [],
        }
        self.last_tool_results = {}

    def _normalize_text(self, text):
        return re.sub(r"\s+", "", text).strip()

    def _extract_name(self, text):
        patterns = [
            r"我叫([^\s，。！？,!.]{1,20})",
            r"我是([^\s，。！？,!.]{1,20})",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def _extract_likes(self, text):
        match = re.search(r"我喜欢(.+)", text)
        if not match:
            return []
        raw = match.group(1)
        raw = re.split(r"[。！？,，]", raw)[0]
        parts = re.split(r"[、和及]", raw)
        items = [item.strip() for item in parts if item.strip()]
        return items

    def update_from_user_query(self, user_query):
        name = self._extract_name(user_query)
        if name:
            self.profile["name"] = name

        likes = self._extract_likes(user_query)
        for item in likes:
            if item not in self.profile["likes"]:
                self.profile["likes"].append(item)

    def update_from_tool_result(self, tool_name, result):
        self.last_tool_results[tool_name] = result

    def build_memory_note(self):
        lines = []
        if self.profile["name"]:
            lines.append(f"- 用户姓名: {self.profile['name']}")
        if self.profile["likes"]:
            lines.append(f"- 用户偏好: {'、'.join(self.profile['likes'])}")
        if "get_current_time" in self.last_tool_results:
            lines.append("- 最近一次时间工具时区: 北京时间 (UTC+8)")
        if not lines:
            return ""
        return "已知用户记忆:\n" + "\n".join(lines)

    def try_answer(self, user_query):
        text = self._normalize_text(user_query)

        if re.search(r"(我是谁|我的名字)", text):
            name = self.profile.get("name")
            if name:
                return f"你叫{name}。"
            return "你还没有告诉我你的名字。"

        if re.search(r"(我喜欢什么|我喜欢啥|我喜欢哪种语言|我喜欢什么语言)", text):
            likes = self.profile.get("likes", [])
            if likes:
                return f"你喜欢{ '、'.join(likes) }。"
            return "你还没有告诉我你喜欢什么。"

        if re.search(r"(刚才.*时间.*时区|刚才的时间是哪个时区|刚才是哪个时区)", text):
            if "get_current_time" in self.last_tool_results:
                return "刚才的时间是北京时间（UTC+8）。"
            return "这轮对话里我还没有获取过时间。"

        return None
