class SafetyMiddleware:
    def __init__(self, high_risk_actions: list):
        self.high_risk = high_risk_actions
        self.confirm_callback = None

    def set_confirm_callback(self, callback):
        self.confirm_callback = callback

    def is_high_risk(self, action_name: str) -> bool:
        return action_name in self.high_risk

    def request_confirmation(self, action_name: str, arguments: dict) -> bool:
        if self.confirm_callback:
            return self.confirm_callback(action_name, arguments)
        else:
            confirm = input(
                f"⚠️ 即将执行高风险操作 {action_name}，参数：{arguments}，确认继续？(Y/N): "
            )
            return confirm.strip().upper() == "Y"