import re


class MemoryStore:
    def __init__(self):
        self.profile = {
            "name": None,
            "likes": [],
        }
        self.last_tool_results = {}
        self.context = {
            "last_time_timezone": None,
        }

    def _normalize_text(self, text):
        return re.sub(r"\s+", "", text).strip()

    def _is_question(self, text):
        normalized = self._normalize_text(text)
        question_tokens = ("?", "？", "吗", "么", "什么", "谁", "哪", "几", "如何")
        return normalized.endswith(("?", "？")) or any(token in normalized for token in question_tokens)

    def _extract_name_value(self, text):
        patterns = [
            r"(?:^|[，。！!\s])我叫([^\s，。！？,!.]{1,20})",
            r"(?:^|[，。！!\s])我是([^\s，。！？,!.]{1,20})",
        ]
        invalid_values = {"谁", "什么", "啥", "哪个", "哪位", "不知道"}
        for pattern in patterns:
            match = re.search(pattern, text)
            if not match:
                continue
            value = match.group(1).strip()
            if value and value not in invalid_values:
                return value
        return None

    def _extract_likes_value(self, text):
        match = re.search(r"(?:^|[，。！!\s])我喜欢(.+)", text)
        if not match:
            return []
        raw = match.group(1)
        raw = re.split(r"[。！？,，]", raw)[0].strip()
        if not raw:
            return []
        # 排除明显提问尾缀，避免把“什么语言”写进偏好
        raw = re.sub(r"(什么|啥|哪种|哪些).*$", "", raw).strip()
        if not raw:
            return []
        parts = re.split(r"[、和及]", raw)
        return [item.strip() for item in parts if item.strip()]

    def _merge_fact(self, field, value):
        if field == "name":
            self.profile["name"] = value
        elif field == "likes":
            for item in value:
                if item not in self.profile["likes"]:
                    self.profile["likes"].append(item)

    def _extract_facts(self, user_query):
        if self._is_question(user_query):
            return {}

        extractors = {
            "name": self._extract_name_value,
            "likes": self._extract_likes_value,
        }
        facts = {}
        for field, extractor in extractors.items():
            value = extractor(user_query)
            if not value:
                continue
            facts[field] = value
        return facts

    def update_from_user_query(self, user_query):
        facts = self._extract_facts(user_query)
        for field, value in facts.items():
            self._merge_fact(field, value)

    def update_from_tool_result(self, tool_name, result):
        self.last_tool_results[tool_name] = result
        if tool_name == "get_current_time":
            self.context["last_time_timezone"] = "北京时间（UTC+8）"

    def update_from_assistant_text(self, text):
        if "北京时间" in text:
            self.context["last_time_timezone"] = "北京时间（UTC+8）"
        elif "CST" in text:
            self.context["last_time_timezone"] = "CST（通常指中国标准时间，UTC+8）"

    def build_memory_note(self):
        lines = []
        if self.profile["name"]:
            lines.append(f"- 用户姓名: {self.profile['name']}")
        if self.profile["likes"]:
            lines.append(f"- 用户偏好: {'、'.join(self.profile['likes'])}")
        if self.context["last_time_timezone"]:
            lines.append(f"- 最近时间相关时区: {self.context['last_time_timezone']}")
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
            timezone = self.context.get("last_time_timezone")
            if timezone:
                return f"刚才的时间是{timezone}。"
            return "这轮对话里我还没有获取过时间。"

        return None
