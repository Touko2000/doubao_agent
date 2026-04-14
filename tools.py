import datetime
import re

TOOLS = [
    {
        "type": "function",
        "name": "get_current_time",
        "description": "获取当前实时时间。必须在用户询问时间相关问题时调用，如：现在几点、当前时间、今天几号等。",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "type": "function",
        "name": "calculator",
        "description": "执行数学计算。必须在用户需要进行数学运算时调用，如：计算、加减乘除、等于、多少等。输入参数是数学表达式字符串。",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "数学表达式，如 3+5*2"
                }
            },
            "required": ["expression"]
        }
    },
    {
        "type": "web_search"
    }
]


def _match_any(text, patterns):
    return any(re.search(pattern, text) for pattern in patterns)


def _time_policy(user_query, _args):
    patterns = [
        r"几点",
        r"时间",
        r"日期",
        r"星期",
        r"周几",
        r"几号",
        r"现在.*(多久|几点|时间)",
        r"当前.*时间",
    ]
    return _match_any(user_query, patterns)


def _calculator_policy(user_query, args):
    patterns = [r"计算", r"加", r"减", r"乘", r"除", r"等于", r"多少", r"[\d\.\+\-\*/\(\)]"]
    if not _match_any(user_query, patterns):
        return False
    expression = str(args.get("expression", "")).strip()
    if not expression:
        return False
    # 只允许数字、空格和基础运算符，避免注入
    return bool(re.fullmatch(r"[\d\.\+\-\*/\(\)\s]+", expression))


TOOL_POLICIES = {
    "get_current_time": {
        "check": _time_policy,
        "deny_message": "工具调用被拒绝：当前用户问题不需要时间工具。请直接回答用户问题。",
    },
    "calculator": {
        "check": _calculator_policy,
        "deny_message": "工具调用被拒绝：请在明确计算意图且表达式合法时调用 calculator。",
    },
}


def should_execute_tool(name, user_query, args):
    policy = TOOL_POLICIES.get(name)
    if not policy:
        return True, ""
    allowed = policy["check"](user_query, args)
    return allowed, ("" if allowed else policy["deny_message"])


def execute_function(name, args):
    if name == "get_current_time":
        beijing_tz = datetime.timezone(datetime.timedelta(hours=8))
        now = datetime.datetime.now(beijing_tz).strftime('%Y-%m-%d %H:%M:%S')
        return f"当前北京时间：{now}"
    if name == "calculator":
        try:
            expression = args["expression"]
            value = eval(expression, {"__builtins__": {}}, {})
            return f"计算结果：{value}"
        except Exception:
            return "计算错误"
    return "未知函数"